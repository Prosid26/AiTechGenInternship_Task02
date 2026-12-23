"""
Database seeding script.

Creates default organization, chatbot, sample FAQs, and widget key for development.
"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import init_db, async_session_factory
from app.core.security import get_password_hash, generate_widget_key, generate_api_key
from app.models.user import User
from app.models.organization import Organization
from app.models.organization_member import OrganizationMember
from app.models.chatbot import Chatbot
from app.models.faq import FAQ
from app.models.widget_key import WidgetKey
from app.models.enums import UserRole, ContentStatus
from app.services.embedding_service import EmbeddingService


async def seed_database():
    """Seed the database with default data."""
    async with async_session_factory() as db:
        # Check if already seeded
        result = await db.execute(select(User).where(User.email == "admin@citefaq.local"))
        if result.scalar_one_or_none():
            print("Database already seeded, skipping...")
            return

        print("Seeding database...")

        # Create admin user
        admin = User(
            email="admin@citefaq.local",
            hashed_password=get_password_hash("admin123"),
            full_name="Admin User",
            is_active=True,
            is_superuser=True,
        )
        db.add(admin)
        await db.flush()

        # Create default organization
        org = Organization(
            name="CiteFAQ Demo",
            slug="citefaq-demo",
            description="Default organization for CiteFAQ demo",
            owner_id=admin.id,
        )
        db.add(org)
        await db.flush()

        # Add owner as member
        member = OrganizationMember(
            organization_id=org.id,
            user_id=admin.id,
            role=UserRole.OWNER,
        )
        db.add(member)

        # Create default chatbot
        chatbot = Chatbot(
            name="CiteFAQ Assistant",
            slug="default",
            description="Default chatbot for CiteFAQ demo",
            organization_id=org.id,
            system_prompt="You are a helpful AI assistant for CiteFAQ Demo. Answer questions based ONLY on the provided FAQ context. If the answer is not in the context, say \"I don't have information about that topic.\" Always cite your sources using the format [Source: FAQ Title]. Be concise and helpful.",
        )
        db.add(chatbot)
        await db.flush()

        # Create widget key
        widget_key = WidgetKey(
            public_key="cfq_pub_default_workspace",
            secret_key=generate_api_key(),
            name="Default Widget Key",
            chatbot_id=chatbot.id,
            is_active=True,
            rate_limit_per_minute=60,
            rate_limit_per_day=10000,
            allowed_origins=["*"],
        )
        db.add(widget_key)

        # Sample FAQs
        sample_faqs = [
            {
                "question": "What is CiteFAQ?",
                "answer": "CiteFAQ is an AI-powered FAQ chatbot that provides accurate answers with citations from your knowledge base. It uses semantic search to find relevant FAQs and generates responses with source attribution.",
                "category": "General",
                "tags": "overview,introduction",
                "priority": 10,
            },
            {
                "question": "How does the citation system work?",
                "answer": "When you ask a question, CiteFAQ searches your FAQ database using vector embeddings to find the most relevant entries. The AI then generates an answer based on those sources and includes citations linking back to the specific FAQs used.",
                "category": "Features",
                "tags": "citations,sources,accuracy",
                "priority": 9,
            },
            {
                "question": "Can I customize the widget appearance?",
                "answer": "Yes! You can customize the widget's primary color, position (bottom-right or bottom-left), theme (light, dark, or auto), title, and welcome message from the chatbot settings.",
                "category": "Customization",
                "tags": "widget,appearance,branding",
                "priority": 8,
            },
            {
                "question": "What LLM providers are supported?",
                "answer": "CiteFAQ supports OpenAI (GPT-4o, GPT-4o-mini), Anthropic (Claude 3 Haiku, Sonnet, Opus), Azure OpenAI, and custom OpenAI-compatible endpoints. You can configure your preferred provider via the LLM_PROVIDER environment variable (none, openai, anthropic, azure_openai, custom).",
                "category": "Technical",
                "tags": "llm,providers,openai,anthropic,azure",
                "priority": 7,
            },
            {
                "question": "How do I embed the widget on my website?",
                "answer": "Add the widget script to your HTML: <script src=\"https://your-domain/widget/citefaq-widget.js\" data-widget-key=\"cfq_pub_default_workspace\" async></script>. Replace the widget key with your own from the dashboard.",
                "category": "Integration",
                "tags": "embed,website,widget,integration",
                "priority": 6,
            },
            {
                "question": "Is my data private and secure?",
                "answer": "Yes. Your FAQ data is stored in your own PostgreSQL database. API communications use HTTPS. Widget keys are scoped to specific chatbots and can be restricted to allowed origins. No data is shared with third parties except your chosen LLM provider for generating responses.",
                "category": "Security",
                "tags": "privacy,security,data,compliance",
                "priority": 5,
            },
            {
                "question": "Can I import FAQs in bulk?",
                "answer": "Yes! You can bulk import FAQs via CSV upload, file upload (.txt, .md, .json, .html), or web crawling. The API accepts arrays of FAQ objects with question, answer, category, tags, and priority. Each FAQ is automatically embedded for semantic search. All imports enter pending_review status for approval.",
                "category": "Features",
                "tags": "import,bulk,faq,management",
                "priority": 4,
            },
            {
                "question": "What are the rate limits for the widget?",
                "answer": "Default widget keys allow 60 requests per minute and 10,000 per day. You can customize these limits when creating widget keys in the dashboard. Rate limits are per widget key.",
                "category": "Technical",
                "tags": "rate-limit,widget,api,limits",
                "priority": 3,
            },
            {
                "question": "How do I create a new chatbot?",
                "answer": "After logging in, create an organization first, then add chatbots within it. Each chatbot has its own FAQs, widget keys, retrieval settings, and chat history. You can configure retrieval mode (FTS, TF-IDF, hybrid, vector), similarity thresholds, and widget appearance per chatbot.",
                "category": "Getting Started",
                "tags": "chatbot,setup,dashboard,organization",
                "priority": 2,
            },
            {
                "question": "Where can I get help or report issues?",
                "answer": "Visit our GitHub repository for documentation, issues, and discussions. You can also email support@citefaq.example.com for direct assistance.",
                "category": "Support",
                "tags": "help,support,github,contact",
                "priority": 1,
            },
        ]

        embedding_service = EmbeddingService()

        for faq_data in sample_faqs:
            faq = FAQ(
                question=faq_data["question"],
                answer=faq_data["answer"],
                category=faq_data["category"],
                tags=faq_data["tags"],
                priority=faq_data["priority"],
                status=ContentStatus.PUBLISHED,
                chatbot_id=chatbot.id,
            )

            # Generate embedding if configured
            if embedding_service.is_configured:
                embedding = await embedding_service.generate_embedding(
                    f"Q: {faq.question}\nA: {faq.answer}"
                )
                if embedding:
                    faq.embedding = embedding

            db.add(faq)

        await db.commit()
        print("Database seeded successfully!")
        print(f"Admin user: admin@citefaq.local / admin123")
        print(f"Organization slug: citefaq-demo")
        print(f"Chatbot slug: default")
        print(f"Widget public key: cfq_pub_default_workspace")


if __name__ == "__main__":
    asyncio.run(init_db())
    asyncio.run(seed_database())