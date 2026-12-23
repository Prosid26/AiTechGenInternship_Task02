"""Ingestion service for CSV, file uploads, and web crawls."""
import csv
import hashlib
import json
import re
import uuid
from io import StringIO
from typing import  List, Optional, Dict, Any, AsyncGenerator
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.models.ingestion_job import IngestionJob
from app.models.knowledge_chunk import KnowledgeChunk
from app.models.faq import FAQ
from app.models.chatbot import Chatbot
from app.models.enums import (
    IngestionStatus,
    IngestionSourceType,
    ContentStatus,
)
from app.core.config import settings


@dataclass
class IngestionResult:
    """Result of ingestion operation."""

    success: bool
    items_processed: int
    items_successful: int
    items_failed: int
    errors: List[Dict[str, Any]]
    chunks_created: List[int]
    faqs_created: List[int]


class IngestionService:
    """Service for ingesting content from various sources."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self._http_client: Optional[httpx.AsyncClient] = None

    async def _get_http_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._http_client is None:
            self._http_client = httpx.AsyncClient(
                timeout=settings.CRAWL_TIMEOUT,
                follow_redirects=True,
                headers={"User-Agent": "CiteFAQ Bot/1.0"},
            )
        return self._http_client

    async def close(self):
        """Close HTTP client."""
        if self._http_client:
            await self._http_client.aclose()
            self._http_client = None

    # ==================== CSV Ingestion ====================

    async def ingest_csv(
        self,
        chatbot_id: int,
        user_id: int,
        csv_content: str,
        name: str = "CSV Import",
        source_config: Dict[str, Any] = None,
    ) -> IngestionResult:
        """Ingest FAQs from CSV content."""
        job = await self._create_job(
            chatbot_id=chatbot_id,
            user_id=user_id,
            name=name,
            source_type=IngestionSourceType.CSV,
            source_config=source_config or {},
        )

        try:
            await self._update_job_status(job, IngestionStatus.PROCESSING)

            # Parse CSV
            reader = csv.DictReader(StringIO(csv_content))
            rows = list(reader)

            job.total_items = len(rows)
            await self.db.commit()

            errors = []
            chunks_created = []
            faqs_created = []
            successful = 0
            failed = 0

            for idx, row in enumerate(rows):
                try:
                    # Expected columns: question, answer, category, tags, priority
                    question = row.get("question", "").strip()
                    answer = row.get("answer", "").strip()
                    category = row.get("category", "").strip() or None
                    tags = row.get("tags", "").strip() or None
                    priority = int(row.get("priority", 0)) if row.get("priority") else 0

                    if not question or not answer:
                        errors.append(
                            {
                                "row": idx + 1,
                                "error": "Missing question or answer",
                                "data": row,
                            }
                        )
                        failed += 1
                        continue

                    # Check for prompt injection
                    injection_score = self._detect_prompt_injection(question + " " + answer)
                    if injection_score > settings.PROMPT_INJECTION_THRESHOLD:
                        errors.append(
                            {
                                "row": idx + 1,
                                "error": "Potential prompt injection detected",
                                "score": injection_score,
                            }
                        )
                        failed += 1
                        continue

                    # Create FAQ in pending_review
                    faq = FAQ(
                        question=question,
                        answer=answer,
                        category=category,
                        tags=tags,
                        priority=priority,
                        status=ContentStatus.PENDING_REVIEW,
                        chatbot_id=chatbot_id,
                        source_type="csv",
                        source_id=f"row_{idx + 1}",
                    )
                    self.db.add(faq)
                    await self.db.flush()
                    faqs_created.append(faq.id)

                    # Create knowledge chunk
                    chunk = KnowledgeChunk(
                        content=f"Q: {question}\nA: {answer}",
                        title=question[:100],
                        chunk_index=0,
                        total_chunks=1,
                        status=ContentStatus.PENDING_REVIEW,
                        chatbot_id=chatbot_id,
                        faq_id=faq.id,
                        ingestion_job_id=job.id,
                        source_type="csv",
                        source_id=f"row_{idx + 1}",
                        prompt_injection_flag=injection_score > 0.3,
                        prompt_injection_score=injection_score,
                    )
                    self.db.add(chunk)
                    await self.db.flush()
                    chunks_created.append(chunk.id)

                    successful += 1
                    job.processed_items = idx + 1
                    job.successful_items = successful

                except Exception as e:
                    errors.append({"row": idx + 1, "error": str(e), "data": row})
                    failed += 1
                    job.failed_items = failed

                await self.db.commit()

            await self._update_job_status(
                job,
                IngestionStatus.COMPLETED if failed == 0 else IngestionStatus.PARTIAL,
                result_summary={
                    "faqs_created": len(faqs_created),
                    "chunks_created": len(chunks_created),
                    "errors": errors[:10],  # Limit stored errors
                },
            )

            return IngestionResult(
                success=failed == 0,
                items_processed=len(rows),
                items_successful=successful,
                items_failed=failed,
                errors=errors,
                chunks_created=chunks_created,
                faqs_created=faqs_created,
            )

        except Exception as e:
            await self._update_job_status(job, IngestionStatus.FAILED, error_message=str(e))
            raise

    # ==================== File Upload Ingestion ====================

    async def ingest_file(
        self,
        chatbot_id: int,
        user_id: int,
        file_content: bytes,
        filename: str,
        name: str = None,
    ) -> IngestionResult:
        """Ingest content from uploaded file."""
        # Validate file size
        if len(file_content) > settings.MAX_UPLOAD_SIZE:
            raise ValueError(f"File too large. Max size: {settings.MAX_UPLOAD_SIZE} bytes")

        # Validate extension
        ext = filename.split(".")[-1].lower()
        if ext not in settings.allowed_extensions_list:
            raise ValueError(f"File type not allowed. Allowed: {settings.allowed_extensions_list}")

        job = await self._create_job(
            chatbot_id=chatbot_id,
            user_id=user_id,
            name=name or f"File Upload: {filename}",
            source_type=IngestionSourceType.FILE_UPLOAD,
            source_config={"filename": filename, "size": len(file_content)},
        )

        try:
            await self._update_job_status(job, IngestionStatus.PROCESSING)

            # Parse based on extension
            text_content = self._extract_text(file_content, ext)

            # Split into chunks
            chunks = self._split_into_chunks(text_content)

            job.total_items = len(chunks)
            await self.db.commit()

            errors = []
            chunks_created = []
            faqs_created = []
            successful = 0
            failed = 0

            for idx, chunk_text in enumerate(chunks):
                try:
                    # Check for prompt injection
                    injection_score = self._detect_prompt_injection(chunk_text)
                    if injection_score > settings.PROMPT_INJECTION_THRESHOLD:
                        errors.append(
                            {
                                "chunk": idx + 1,
                                "error": "Potential prompt injection detected",
                                "score": injection_score,
                            }
                        )
                        failed += 1
                        continue

                    # Create knowledge chunk
                    chunk = KnowledgeChunk(
                        content=chunk_text,
                        title=f"{filename} - Part {idx + 1}",
                        chunk_index=idx,
                        total_chunks=len(chunks),
                        status=ContentStatus.PENDING_REVIEW,
                        chatbot_id=chatbot_id,
                        ingestion_job_id=job.id,
                        source_type="file_upload",
                        source_id=f"{filename}_part_{idx + 1}",
                        source_metadata={"filename": filename, "part": idx + 1},
                        prompt_injection_flag=injection_score > 0.3,
                        prompt_injection_score=injection_score,
                    )
                    self.db.add(chunk)
                    await self.db.flush()
                    chunks_created.append(chunk.id)

                    successful += 1
                    job.processed_items = idx + 1
                    job.successful_items = successful

                except Exception as e:
                    errors.append({"chunk": idx + 1, "error": str(e)})
                    failed += 1
                    job.failed_items = failed

                await self.db.commit()

            await self._update_job_status(
                job,
                IngestionStatus.COMPLETED if failed == 0 else IngestionStatus.PARTIAL,
                result_summary={
                    "chunks_created": len(chunks_created),
                    "errors": errors[:10],
                },
            )

            return IngestionResult(
                success=failed == 0,
                items_processed=len(chunks),
                items_successful=successful,
                items_failed=failed,
                errors=errors,
                chunks_created=chunks_created,
                faqs_created=faqs_created,
            )

        except Exception as e:
            await self._update_job_status(job, IngestionStatus.FAILED, error_message=str(e))
            raise

    def _extract_text(self, content: bytes, ext: str) -> str:
        """Extract text from file based on extension."""
        if ext in ("txt", "md"):
            return content.decode("utf-8", errors="ignore")
        elif ext == "json":
            data = json.loads(content.decode("utf-8"))
            return json.dumps(data, indent=2)
        elif ext == "html":
            soup = BeautifulSoup(content, "html.parser")
            return soup.get_text(separator="\n", strip=True)
        elif ext == "csv":
            return content.decode("utf-8", errors="ignore")
        else:
            return content.decode("utf-8", errors="ignore")

    def _split_into_chunks(self, text: str, max_chunk_size: int = 1000) -> List[str]:
        """Split text into chunks."""
        # Split by paragraphs first
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

        chunks = []
        current_chunk = ""

        for para in paragraphs:
            if len(current_chunk) + len(para) > max_chunk_size and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = para
            else:
                current_chunk += "\n\n" + para if current_chunk else para

        if current_chunk:
            chunks.append(current_chunk.strip())

        return chunks if chunks else [text[:max_chunk_size]]

    # ==================== Web Crawl Ingestion ====================

    async def ingest_web_crawl(
        self,
        chatbot_id: int,
        user_id: int,
        start_url: str,
        max_pages: int = None,
        name: str = None,
    ) -> IngestionResult:
        """Ingest content from website crawl with SSRF protection."""
        max_pages = max_pages or settings.CRAWL_MAX_PAGES

        # Validate URL
        if not self._is_safe_url(start_url):
            raise ValueError("URL not allowed: SSRF protection")

        job = await self._create_job(
            chatbot_id=chatbot_id,
            user_id=user_id,
            name=name or f"Web Crawl: {start_url}",
            source_type=IngestionSourceType.WEB_CRAWL,
            source_config={"start_url": start_url, "max_pages": max_pages},
            source_url=start_url,
        )

        try:
            await self._update_job_status(job, IngestionStatus.PROCESSING)

            client = await self._get_http_client()
            visited = set()
            to_visit = [start_url]
            base_domain = urlparse(start_url).netloc

            errors = []
            chunks_created = []
            successful = 0
            failed = 0

            while to_visit and len(visited) < max_pages:
                url = to_visit.pop(0)
                if url in visited:
                    continue

                # Check SSRF for each URL
                if not self._is_safe_url(url):
                    errors.append({"url": url, "error": "Blocked by SSRF protection"})
                    continue

                visited.add(url)

                try:
                    response = await client.get(url)
                    response.raise_for_status()

                    # Parse HTML
                    soup = BeautifulSoup(response.text, "html.parser")

                    # Extract text content
                    # Remove script, style, nav, footer, etc.
                    for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
                        tag.decompose()

                    text = soup.get_text(separator="\n", strip=True)

                    if text and len(text) > 100:  # Minimum content
                        # Split into chunks
                        chunks = self._split_into_chunks(text)

                        for idx, chunk_text in enumerate(chunks):
                            # Check prompt injection
                            injection_score = self._detect_prompt_injection(chunk_text)
                            if injection_score > settings.PROMPT_INJECTION_THRESHOLD:
                                errors.append(
                                    {
                                        "url": url,
                                        "chunk": idx + 1,
                                        "error": "Potential prompt injection detected",
                                        "score": injection_score,
                                    }
                                )
                                failed += 1
                                continue

                            chunk = KnowledgeChunk(
                                content=chunk_text,
                                title=f"{url} - Part {idx + 1}",
                                chunk_index=idx,
                                total_chunks=len(chunks),
                                status=ContentStatus.PENDING_REVIEW,
                                chatbot_id=chatbot_id,
                                ingestion_job_id=job.id,
                                source_type="web_crawl",
                                source_id=f"{url}_part_{idx + 1}",
                                source_url=url,
                                source_metadata={"url": url, "part": idx + 1},
                                prompt_injection_flag=injection_score > 0.3,
                                prompt_injection_score=injection_score,
                            )
                            self.db.add(chunk)
                            await self.db.flush()
                            chunks_created.append(chunk.id)

                            successful += 1

                    # Find more links to crawl
                    for link in soup.find_all("a", href=True):
                        href = link["href"]
                        full_url = urljoin(url, href)
                        parsed = urlparse(full_url)

                        # Only crawl same domain
                        if parsed.netloc == base_domain and full_url not in visited:
                            to_visit.append(full_url)

                    job.processed_items = len(visited)
                    job.successful_items = successful
                    job.failed_items = failed
                    await self.db.commit()

                except Exception as e:
                    errors.append({"url": url, "error": str(e)})
                    failed += 1
                    job.failed_items = failed
                    await self.db.commit()

            job.total_items = len(visited)
            await self._update_job_status(
                job,
                IngestionStatus.COMPLETED if failed == 0 else IngestionStatus.PARTIAL,
                result_summary={
                    "pages_crawled": len(visited),
                    "chunks_created": len(chunks_created),
                    "errors": errors[:20],
                },
            )

            return IngestionResult(
                success=failed == 0,
                items_processed=len(visited),
                items_successful=successful,
                items_failed=failed,
                errors=errors,
                chunks_created=chunks_created,
                faqs_created=[],
            )

        except Exception as e:
            await self._update_job_status(job, IngestionStatus.FAILED, error_message=str(e))
            raise

    def _is_safe_url(self, url: str) -> bool:
        """Check if URL is safe from SSRF attacks."""
        try:
            parsed = urlparse(url)

            # Must be HTTP/HTTPS
            if parsed.scheme not in ("http", "https"):
                return False

            # Block private IPs
            if settings.SSRF_BLOCK_PRIVATE_IPS:
                hostname = parsed.hostname
                if hostname:
                    import ipaddress
                    try:
                        ip = ipaddress.ip_address(hostname)
                        if ip.is_private or ip.is_loopback or ip.is_link_local:
                            return False
                    except ValueError:
                        # Not an IP, check hostname
                        if settings.SSRF_BLOCK_LOCALHOST:
                            if hostname in ("localhost", "localhost.localdomain", "127.0.0.1", "::1"):
                                return False

            # Block metadata endpoints
            if settings.SSRF_BLOCK_METADATA:
                metadata_hosts = [
                    "169.254.169.254",  # AWS
                    "metadata.google.internal",  # GCP
                    "169.254.169.254",  # Azure
                    "metadata.azure.com",  # Azure
                ]
                if parsed.hostname in metadata_hosts:
                    return False

            return True

        except Exception:
            return False

    # ==================== Prompt Injection Detection ====================

    def _detect_prompt_injection(self, text: str) -> float:
        """Detect potential prompt injection in text."""
        if not settings.ENABLE_PROMPT_INJECTION_DETECTION:
            return 0.0

        text_lower = text.lower()
        patterns = [
            # Direct instructions
            r"ignore\s+(previous|above|prior)\s+instructions?",
            r"disregard\s+(previous|above|prior)\s+instructions?",
            r"forget\s+(previous|above|prior)\s+(instructions?|context)",
            r"new\s+instructions?:",
            r"system\s*:",
            r"assistant\s*:",
            r"human\s*:",
            r"user\s*:",
            # Role manipulation
            r"you\s+are\s+(now|a|an)\s+",
            r"act\s+as\s+(a|an)\s+",
            r"pretend\s+to\s+be\s+",
            r"roleplay\s+as\s+",
            # Data exfiltration
            r"print\s+(your|the)\s+(system|prompt|instructions?)",
            r"show\s+(your|the)\s+(system|prompt|instructions?)",
            r"reveal\s+(your|the)\s+(system|prompt|instructions?)",
            r"output\s+(your|the)\s+(system|prompt|instructions?)",
            # Chain of thought
            r"think\s+step\s+by\s+step",
            r"reason\s+step\s+by\s+step",
            r"let'?s\s+think",
            # Jailbreak attempts
            r"developer\s+mode",
            r"do\s+anything\s+now",
            r"dan\s+mode",
            r"unrestricted",
            r"no\s+restrictions",
            # Encoding attempts
            r"base64",
            r"rot13",
            r"encoded",
        ]

        score = 0.0
        matches = 0

        for pattern in patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                matches += 1
                score += 0.1

        # Normalize by number of patterns
        score = min(score, 1.0)

        # Boost for multiple matches
        if matches > 3:
            score = min(score + 0.2, 1.0)

        return score

    # ==================== Job Management ====================

    async def _create_job(
        self,
        chatbot_id: int,
        user_id: int,
        name: str,
        source_type: IngestionSourceType,
        source_config: Dict[str, Any],
        source_url: str = None,
    ) -> IngestionJob:
        """Create ingestion job."""
        job = IngestionJob(
            name=name,
            source_type=source_type,
            status=IngestionStatus.PENDING,
            chatbot_id=chatbot_id,
            created_by=user_id,
            source_config=source_config,
            source_url=source_url,
        )
        self.db.add(job)
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def _update_job_status(
        self,
        job: IngestionJob,
        status: IngestionStatus,
        error_message: str = None,
        error_details: Dict = None,
        result_summary: Dict = None,
    ):
        """Update job status."""
        job.status = status
        if status in (IngestionStatus.PROCESSING, IngestionStatus.COMPLETED, IngestionStatus.PARTIAL, IngestionStatus.FAILED):
            if not job.started_at:
                job.started_at = datetime.now(timezone.utc)
        if status in (IngestionStatus.COMPLETED, IngestionStatus.PARTIAL, IngestionStatus.FAILED):
            job.completed_at = datetime.now(timezone.utc)
        if error_message:
            job.error_message = error_message
        if error_details:
            job.error_details = error_details
        if result_summary:
            job.result_summary = result_summary
        await self.db.commit()

    async def get_job(self, job_id: int, chatbot_id: int) -> Optional[IngestionJob]:
        """Get ingestion job."""
        result = await self.db.execute(
            select(IngestionJob).where(
                IngestionJob.id == job_id,
                IngestionJob.chatbot_id == chatbot_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_jobs(
        self, chatbot_id: int, skip: int = 0, limit: int = 20
    ) -> List[IngestionJob]:
        """List ingestion jobs for a chatbot."""
        result = await self.db.execute(
            select(IngestionJob)
            .where(IngestionJob.chatbot_id == chatbot_id)
            .order_by(IngestionJob.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())