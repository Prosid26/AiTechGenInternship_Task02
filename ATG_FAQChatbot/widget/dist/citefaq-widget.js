var ATG_FAQChatbotWidget=(function(f){"use strict";const c={bot:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><path d="M8 11h8M12 17v4"/><circle cx="8" cy="8" r="1"/><circle cx="16" cy="8" r="1"/></svg>',close:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>',send:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>',user:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',error:'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',typing:'<div class="widget-typing-dot"></div><div class="widget-typing-dot"></div><div class="widget-typing-dot"></div>'};let e={isOpen:!1,messages:[],inputValue:"",isSending:!1,error:null,sessionId:null,config:null},g=null,m=null,h="",v="";function _(t){return t.replace(/\*\*(.*?)\*\*/g,"<strong>$1</strong>").replace(/\*(.*?)\*/g,"<em>$1</em>").replace(/`(.*?)`/g,'<code style="background:#f3f4f6;padding:2px 6px;border-radius:4px;font-family:monospace;font-size:0.9em">$1</code>').replace(/\n/g,"<br />")}function A(t,i){const o=parseInt(t.replace("#",""),16),r=Math.round(2.55*i),a=Math.max(0,Math.min(255,(o>>16)+r)),l=Math.max(0,Math.min(255,(o>>8&255)+r)),d=Math.max(0,Math.min(255,(o&255)+r));return"#"+(16777216+a*65536+l*256+d).toString(16).slice(1)}function s(t){const i=document.createElement("template");return i.innerHTML=t.trim(),i.content.firstElementChild}function M(){const t=e.config?.widget_primary_color||"#3B82F6",i=s(`
    <button class="widget-button" aria-label="Open chat" style="background-color: ${t};">
      ${c.bot}
    </button>
  `);return i.addEventListener("click",()=>{e.isOpen=!0,w()}),i}function E(){if(!e.isOpen||!e.config)return null;const t=e.config.widget_primary_color,i=s('<div class="widget-window" role="dialog" aria-label="Chat" aria-modal="true"></div>'),o=s(`
    <header class="widget-header" style="background-color: ${t};">
      <h2 class="widget-title">${p(e.config.widget_title)}</h2>
      <button class="widget-close" aria-label="Close chat">${c.close}</button>
    </header>
  `);if(o.querySelector(".widget-close")?.addEventListener("click",()=>{e.isOpen=!1,w()}),i.appendChild(o),e.error){const n=s(`
      <div class="widget-error" role="alert">
        ${c.error}
        ${p(e.error)}
      </div>
    `);i.appendChild(n)}const r=s('<div class="widget-messages" role="log" aria-live="polite"></div>');if(e.messages.length===0){const n=s(`
      <div class="widget-welcome">
        <div class="widget-welcome-icon">${c.bot}</div>
        <p class="widget-welcome-text">${p(e.config.workspace_name)}</p>
        <p class="widget-welcome-subtext">${p(e.config.widget_welcome_message)}</p>
      </div>
    `);r.appendChild(n)}else e.messages.forEach((n,T)=>{const k=s(`
        <div class="widget-message ${n.role}">
          <div class="widget-avatar">${n.role==="user"?c.user:c.bot}</div>
          <div class="widget-bubble"></div>
        </div>
      `),$=k.querySelector(".widget-bubble");if($.innerHTML=_(n.content),n.citations&&n.citations.length>0){const S=s('<div class="widget-citations"></div>');n.citations.forEach(b=>{const F=s(`
            <div class="widget-citation">
              <div class="widget-citation-header">
                <span>Source: ${p(b.question)}</span>
                <span class="widget-citation-score">${Math.round(b.relevance_score*100)}%</span>
              </div>
              <div class="widget-citation-snippet">${p(b.answer.slice(0,200))}...</div>
            </div>
          `);S.appendChild(F)}),$.appendChild(S)}r.appendChild(k)});if(e.isSending){const n=s(`
      <div class="widget-typing" aria-label="AI is typing">
        ${c.typing}
      </div>
    `);r.appendChild(n)}const a=document.createElement("div");r.appendChild(a),i.appendChild(r),setTimeout(()=>{a.scrollIntoView({behavior:"smooth"})},0);const l=s(`
    <form class="widget-input-area">
      <div class="widget-input-wrapper">
        <input
          type="text"
          class="widget-input"
          placeholder="Type a message..."
          ${e.isSending?"disabled":""}
          aria-label="Message"
        />
        <button
          type="submit"
          class="widget-send"
          ${!e.inputValue.trim()||e.isSending?"disabled":""}
          aria-label="Send message"
          style="background-color: ${t};"
        >
          ${c.send}
        </button>
      </div>
    </form>
  `),d=l.querySelector(".widget-input"),u=l.querySelector(".widget-send");return d.value=e.inputValue,d.addEventListener("input",n=>{e.inputValue=n.target.value,u.disabled=!e.inputValue.trim()||e.isSending}),d.addEventListener("keydown",n=>{n.key==="Enter"&&!n.shiftKey&&(n.preventDefault(),x())}),l.addEventListener("submit",n=>{n.preventDefault(),x()}),i.appendChild(l),i}async function x(){if(!e.inputValue.trim()||e.isSending||!e.config)return;const t=e.inputValue;e.inputValue="",e.error=null,e.messages.push({role:"user",content:t}),e.isSending=!0,w();try{const i=await fetch(`${v}/api/v1/widget/chat`,{method:"POST",headers:{"Content-Type":"application/json","X-Widget-Key":h},body:JSON.stringify({message:t,session_id:e.sessionId,widget_key:h})});if(!i.ok)throw new Error("Failed to send message");const o=await i.json();e.sessionId=o.session_id;const r=o.citations.map(a=>({faq_id:a.faq_id,question:a.question,answer:a.answer,relevance_score:a.relevance_score}));e.messages.push({role:"assistant",content:o.message,citations:r})}catch(i){e.error="Failed to send message. Please try again.",console.error("Widget chat error:",i)}finally{e.isSending=!1,w()}}function p(t){const i=document.createElement("div");return i.textContent=t,i.innerHTML}function w(){if(!g)return;const t=g.querySelector("style");g.innerHTML="",t&&g.appendChild(t);const i=M();if(g.appendChild(i),e.isOpen){const o=E();o&&g.appendChild(o)}}async function y(){const t=document.currentScript;if(!t){console.error("ATG_FAQChatbot Widget: Could not find script tag");return}h=t.getAttribute("data-widget-key")||"",v=t.getAttribute("data-api-url")||"";const i=t.getAttribute("data-position")||"bottom-right",o=t.getAttribute("data-theme")||"auto",r=t.getAttribute("data-primary-color")||"#3B82F6";if(!h){console.error("ATG_FAQChatbot Widget: Missing data-widget-key attribute");return}m=document.createElement("div"),m.id="atg-faqchatbot-widget-host";const a={"bottom-right":{bottom:"20px",right:"20px"},"bottom-left":{bottom:"20px",left:"20px"},"top-right":{top:"20px",right:"20px"},"top-left":{top:"20px",left:"20px"}};Object.assign(m.style,{position:"fixed",zIndex:"2147483647",...a[i]}),document.body.appendChild(m),g=m.attachShadow({mode:"open"});const l=document.createElement("style");l.textContent=`
    :host {
      --widget-primary: ${r};
      --widget-primary-hover: ${A(r,-20)};
      all: initial;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      -webkit-font-smoothing: antialiased;
      -moz-osx-font-smoothing: grayscale;
    }
    * { box-sizing: border-box; }
  `,g.appendChild(l);try{const d=await fetch(`${v}/api/v1/widget/config/${h}`);if(!d.ok)throw new Error("Failed to load config");const u=await d.json();i&&(u.widget_position=i),o&&(u.widget_theme=o),r&&(u.widget_primary_color=r),e.config=u,w()}catch(d){console.error("ATG_FAQChatbot Widget: Failed to load config",d)}}document.readyState==="loading"?document.addEventListener("DOMContentLoaded",y):y();const C=t=>{const i=document.createElement("script");i.src=document.currentScript?.src||"",i.setAttribute("data-widget-key",t.widgetKey),t.apiUrl&&i.setAttribute("data-api-url",t.apiUrl),t.position&&i.setAttribute("data-position",t.position),t.theme&&i.setAttribute("data-theme",t.theme),t.primaryColor&&i.setAttribute("data-primary-color",t.primaryColor),document.body.appendChild(i)};return window.ATG_FAQChatbot={init:C},window.CiteFAQ={init:C},f.initWidget=y,Object.defineProperty(f,Symbol.toStringTag,{value:"Module"}),f})({});
