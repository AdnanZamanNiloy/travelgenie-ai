import streamlit as st
import streamlit.components.v1 as components
import requests
import json
import os
import time

st.set_page_config(
    page_title="TravelGenie – AI-Powered Travel Planner",
    page_icon="✈",
    layout="wide",
    initial_sidebar_state="expanded",
)

IC = {
    "plane": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/></svg>',
    "globe": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg>',
    "calendar": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/></svg>',
    "wallet": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12V7H5a2 2 0 0 1 0-4h14v4"/><path d="M3 5v14a2 2 0 0 0 2 2h16v-5"/><path d="M18 12a2 2 0 0 0 0 4h4v-4Z"/></svg>',
    "users": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "compass": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg>',
    "cloud": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/></svg>',
    "sparkles": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/><path d="M5 3v4"/><path d="M19 17v4"/><path d="M3 5h4"/><path d="M17 19h4"/></svg>',
    "shield": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/></svg>',
    "download": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/></svg>',
    "hotel": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2Z"/><path d="m9 16 .348-.24c1.465-1.013 3.84-1.013 5.304 0L15 16"/><path d="M8 7h.01"/><path d="M16 7h.01"/><path d="M12 7h.01"/><path d="M12 11h.01"/><path d="M16 11h.01"/><path d="M8 11h.01"/></svg>',
    "restaurant": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2v0a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/></svg>',
    "alert_circle": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/></svg>',
    "lightbulb": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/></svg>',
    "backpack": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 10a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4v10a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2Z"/><path d="M9 6V4a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/><path d="M8 21v-5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v5"/><path d="M8 10h8"/><path d="M8 18h8"/></svg>',
    "route": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/></svg>',
    "settings": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/></svg>',
    "file_text": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M10 9H8"/><path d="M16 13H8"/><path d="M16 17H8"/></svg>',
    "home": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    "star": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
    "bookmark": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z"/></svg>',
    "zap": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/></svg>',
    "info": '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>',
}

# ── CSS (injected first) ────────────────────────────────────────
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
:root{--primary:#4F46E5;--primary-light:#6366F1;--accent:#818CF8;--success:#22C55E;--warning:#F59E0B;--danger:#EF4444;--bg-dark:#0F172A;--bg-surface:#1E293B;--bg-card:#273449;--text-primary:#F8FAFC;--text-secondary:#94A3B8;--text-muted:#64748B;--border:rgba(255,255,255,0.08);--border-light:rgba(255,255,255,0.12);--radius:12px;--gap:14px}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
.stApp{background:var(--bg-dark)!important;font-family:'Inter',-apple-system,BlinkMacSystemFont,sans-serif}

/* Sidebar */
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#0F172A 0%,#1a1f3a 100%)!important;border-right:1px solid var(--border)!important}
section[data-testid="stSidebar"]>div{padding-top:.8rem!important;padding-bottom:0!important}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]{padding:0!important}
.sg-brand{padding:.5rem .8rem;margin-bottom:.3rem;background:linear-gradient(135deg,rgba(79,70,229,.15),rgba(99,102,241,.08));border-radius:8px;border:1px solid rgba(79,70,229,.2)}
.sg-brand h2{font-size:.95rem!important;font-weight:800!important;background:linear-gradient(135deg,#818CF8,#4F46E5);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0!important}
.sg-brand p{color:var(--text-muted);font-size:.58rem!important;margin:1px 0 0!important;text-transform:uppercase;letter-spacing:.5px}
.sg-sec{margin:.25rem 0}
.sg-sec-t{font-size:.52rem;text-transform:uppercase;letter-spacing:1.5px;color:var(--text-muted);padding:.3rem .5rem .1rem;font-weight:600}
.sg-nav{display:flex;align-items:center;gap:.4rem;padding:.28rem .5rem;border-radius:6px;color:var(--text-secondary);font-size:.7rem;font-weight:500;cursor:pointer;transition:all .15s;border:1px solid transparent;text-decoration:none}
.sg-nav:hover{background:rgba(79,70,229,.1);color:var(--text-primary)}
.sg-nav.active{background:linear-gradient(135deg,rgba(79,70,229,.2),rgba(99,102,241,.1));color:var(--accent);border-color:rgba(79,70,229,.3)}
.sg-dot{width:4px;height:4px;border-radius:50%;background:var(--success);flex-shrink:0}

/* Compact form widgets */
[data-testid="stColumn"]:first-child [data-testid="stVerticalBlock"]>div{margin-bottom:2px!important}
[data-testid="stColumn"]:first-child .stNumberInput>div>div>input{padding:2px 8px!important;font-size:.75rem}
[data-testid="stColumn"]:first-child .stTextInput>div>div>input{padding:4px 8px!important;font-size:.75rem}
[data-testid="stColumn"]:first-child .stTextArea>div>div>textarea{padding:4px 8px!important;font-size:.75rem}
[data-testid="stColumn"]:first-child .stMultiSelect>div>div{padding:2px 6px!important}
[data-testid="stColumn"]:first-child .stSelectbox>div>div{padding:2px 6px!important}
[data-testid="stColumn"]:first-child label{font-size:.7rem!important;padding-bottom:0!important}

/* Hero */
.sg-hero{text-align:center;padding:.55rem 1.2rem;background:linear-gradient(135deg,rgba(79,70,229,.08),rgba(99,102,241,.04));border-radius:10px;margin-bottom:12px;border:1px solid var(--border);position:relative;overflow:hidden}
.sg-hero::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,var(--primary),var(--accent),transparent)}
.sg-hero h1{font-size:1.2rem;font-weight:800;background:linear-gradient(135deg,#818CF8,#4F46E5,#6366F1);-webkit-background-clip:text;-webkit-text-fill-color:transparent;margin:0;line-height:1.2}
.sg-hero p{color:var(--text-secondary);font-size:.75rem;margin-top:2px}
.sg-badge{display:inline-flex;align-items:center;gap:.25rem;padding:.18rem .5rem;border-radius:12px;font-size:.62rem;font-weight:600;background:rgba(79,70,229,.1);color:var(--accent);border:1px solid rgba(79,70,229,.2)}

/* Grid: form left sticky | content right scroll */
.sg-grid{display:grid;grid-template-columns:minmax(300px,1fr) minmax(0,2.2fr);gap:var(--gap);align-items:start}

/* Make Streamlit's first column sticky */
[data-testid="stHorizontalBlock"]{overflow:visible!important;gap:10px!important}
[data-testid="stColumn"]:first-child{position:sticky;top:12px;z-index:10;align-self:flex-start}
[data-testid="stColumn"]:last-child{padding-top:0!important}

/* Content */
.sg-content{min-width:0}

/* Stats */
.sg-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:12px}
.sg-stat{background:linear-gradient(135deg,var(--bg-card),var(--bg-surface));border:1px solid var(--border);border-radius:var(--radius);padding:.65rem .5rem;text-align:center;transition:all .2s;position:relative;overflow:hidden}
.sg-stat::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,var(--primary),var(--accent));opacity:0;transition:opacity .2s}
.sg-stat:hover::before{opacity:1}
.sg-stat:hover{transform:translateY(-1px);border-color:var(--border-light)}
.sg-si{width:28px;height:28px;border-radius:7px;display:flex;align-items:center;justify-content:center;margin:0 auto .3rem}
.sg-si.c1{background:rgba(79,70,229,.15);color:var(--accent)}
.sg-si.c2{background:rgba(34,197,94,.15);color:var(--success)}
.sg-si.c3{background:rgba(245,158,11,.15);color:var(--warning)}
.sg-si.c4{background:rgba(239,68,68,.15);color:var(--danger)}
.sg-sv{font-size:1.15rem;font-weight:800;color:var(--text-primary);line-height:1}
.sg-sl{color:var(--text-muted);font-size:.58rem;font-weight:600;text-transform:uppercase;letter-spacing:.7px;margin-top:.15rem}

/* Sticky summary */
.sg-sticky{position:sticky;top:12px;background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius);padding:.7rem;margin-bottom:12px;z-index:5}

/* Sections */
.sg-s{background:var(--bg-card);border:1px solid var(--border);border-radius:var(--radius);padding:.7rem .85rem;margin-bottom:8px}
.sg-st{font-size:.82rem;font-weight:700;color:var(--text-primary);margin-bottom:.4rem;display:flex;align-items:center;gap:.35rem}

/* Timeline */
.sg-tl{background:linear-gradient(135deg,var(--bg-surface),var(--bg-card));border:1px solid var(--border);border-radius:8px;padding:.5rem .7rem;margin:2px 0;display:flex;gap:.6rem;align-items:flex-start;transition:all .15s}
.sg-tl:hover{border-color:var(--primary);transform:translateX(2px)}
.sg-tt{font-size:.65rem;font-weight:700;color:var(--accent);min-width:40px;padding:.15rem .3rem;background:rgba(79,70,229,.1);border-radius:4px;text-align:center;flex-shrink:0}
.sg-tb{flex:1;min-width:0}
.sg-ti{font-size:.78rem;font-weight:600;color:var(--text-primary);margin-bottom:0}
.sg-td{font-size:.68rem;color:var(--text-secondary);line-height:1.25}
.sg-tm{display:flex;gap:.3rem;margin-top:.2rem;flex-wrap:wrap}
.sg-b{font-size:.58rem;padding:.08rem .3rem;border-radius:3px;font-weight:600}
.sg-b.p{background:rgba(79,70,229,.1);color:var(--accent)}
.sg-b.s{background:rgba(34,197,94,.1);color:var(--success)}
.sg-b.w{background:rgba(245,158,11,.1);color:var(--warning)}
.sg-b.d{background:rgba(239,68,68,.1);color:var(--danger)}

/* Budget */
.sg-br{display:flex;justify-content:space-between;align-items:center;padding:.35rem 0;border-bottom:1px solid var(--border)}
.sg-br:last-child{border-bottom:none}
.sg-bl{color:var(--text-secondary);font-size:.75rem;display:flex;align-items:center;gap:.35rem}
.sg-bv{color:var(--text-primary);font-weight:700;font-size:.78rem}
.sg-bt{background:linear-gradient(135deg,rgba(79,70,229,.1),rgba(99,102,241,.05));border:1px solid rgba(79,70,229,.2);border-radius:7px;padding:.45rem .6rem;margin-top:.25rem;display:flex;justify-content:space-between;align-items:center}

/* Day */
.sg-day{background:linear-gradient(135deg,var(--bg-surface),var(--bg-card));border:1px solid var(--border);border-radius:8px;padding:.5rem .7rem;margin-bottom:2px;display:flex;align-items:center;gap:.5rem}
.sg-dn{width:26px;height:26px;border-radius:7px;background:linear-gradient(135deg,var(--primary),var(--primary-light));color:white;font-weight:800;font-size:.72rem;display:flex;align-items:center;justify-content:center;flex-shrink:0}

/* Emergency */
.sg-em{background:linear-gradient(135deg,rgba(239,68,68,.08),rgba(239,68,68,.03));border:1px solid rgba(239,68,68,.2);border-radius:7px;padding:.4rem .6rem;margin:2px 0}

/* Tips */
.sg-tip{background:linear-gradient(135deg,var(--bg-surface),var(--bg-card));border:1px solid var(--border);border-left:3px solid var(--success);border-radius:0 7px 7px 0;padding:.4rem .6rem;margin:2px 0}
.sg-tip.w{border-left-color:var(--warning)}
.sg-tip.i{border-left-color:var(--accent)}

/* Export */
.sg-ex{background:var(--bg-card);border:1px solid var(--border);border-radius:8px;padding:.7rem;text-align:center;transition:all .2s}
.sg-ex:hover{border-color:var(--primary);transform:translateY(-1px);box-shadow:0 4px 14px rgba(79,70,229,.12)}
.sg-exi{width:30px;height:30px;border-radius:8px;display:flex;align-items:center;justify-content:center;margin:0 auto .4rem;background:rgba(79,70,229,.1);color:var(--accent)}

/* Empty */
.sg-empty{text-align:center;padding:2rem 1rem;background:linear-gradient(135deg,rgba(79,70,229,.06),rgba(99,102,241,.03));border-radius:12px;border:1px dashed rgba(79,70,229,.3);margin:1rem 0}
.sg-ei{width:42px;height:42px;border-radius:11px;background:linear-gradient(135deg,rgba(79,70,229,.15),rgba(99,102,241,.1));display:flex;align-items:center;justify-content:center;margin:0 auto .6rem;color:var(--accent);font-size:1.1rem}

/* Progress */
.sg-pg{width:100%;height:3px;background:var(--bg-surface);border-radius:2px;overflow:hidden;margin:.3rem 0}
.sg-pf{height:100%;background:linear-gradient(90deg,var(--primary),var(--accent));border-radius:2px;transition:width .4s}

/* Streamlit overrides */
.stButton>button{background:linear-gradient(135deg,var(--primary),var(--primary-light))!important;color:white!important;border:none!important;border-radius:8px!important;padding:.45rem 1rem!important;font-weight:600!important;font-family:'Inter',sans-serif!important;transition:all .2s!important}
.stButton>button:hover{transform:translateY(-1px);box-shadow:0 4px 12px rgba(79,70,229,.4)}
.stSelectbox>div>div,.stNumberInput>div>div>input,.stTextInput>div>div>input,.stTextArea>div>div>textarea{background:var(--bg-surface)!important;border-color:var(--border)!important;border-radius:7px!important;color:var(--text-primary)!important}
.stMultiSelect>div>div{background:var(--bg-surface)!important}
.stExpander{background:var(--bg-surface)!important;border-color:var(--border)!important;border-radius:8px!important}

/* Responsive */
@media(max-width:1200px){.sg-grid{grid-template-columns:1fr}[data-testid="stColumn"]:first-child{position:static}.sg-stats{grid-template-columns:repeat(2,1fr)}}
@media(max-width:768px){.sg-stats{grid-template-columns:1fr}}
</style>""", unsafe_allow_html=True)

API_URL = os.getenv("API_URL", "http://localhost:8000")

# ── Sidebar ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div class="sg-brand">
        <h2>{IC["sparkles"]} TravelGenie</h2>
        <p>AI-Powered Travel Planner</p>
    </div>
    """, unsafe_allow_html=True)

    nav_items = [
        ("hero", f'{IC["home"]} Dashboard'),
        ("planner", f'{IC["compass"]} Trip Planner'),
        ("itinerary", f'{IC["calendar"]} Itinerary'),
        ("budget", f'{IC["wallet"]} Budget'),
        ("weather", f'{IC["cloud"]} Weather'),
        ("recommendations", f'{IC["star"]} Recommendations'),
        ("exports", f'{IC["download"]} Exports'),
    ]
    nav_html = "".join(
        f'<a class="sg-nav{" active" if i==0 else ""}" data-section="{sid}" href="#{sid}">{icon}</a>'
        for i, (sid, icon) in enumerate(nav_items)
    )
    st.markdown(f"""
    <div class="sg-sec">
        <div class="sg-sec-t">Navigation</div>
        {nav_html}
    </div>
    <div class="sg-sec">
        <div class="sg-sec-t">AI Agents</div>
        <div class="sg-nav"><span class="sg-dot"></span> Planner</div>
        <div class="sg-nav"><span class="sg-dot"></span> Itinerary</div>
        <div class="sg-nav"><span class="sg-dot"></span> Budget</div>
        <div class="sg-nav"><span class="sg-dot"></span> Weather</div>
        <div class="sg-nav"><span class="sg-dot"></span> Recommendation</div>
    </div>
    <div class="sg-sec">
        <div class="sg-sec-t">System</div>
        <div class="sg-nav"><span class="sg-dot"></span> API Status</div>
        <div class="sg-nav"><span class="sg-dot"></span> Security</div>
    </div>
    """, unsafe_allow_html=True)

    api_url = st.text_input("API URL", value=API_URL, help="Backend API URL", label_visibility="collapsed")
    st.markdown('<div style="padding:.3rem;color:var(--text-muted);font-size:.58rem;text-align:center;margin-top:.3rem;">TravelGenie v1.0.0</div>', unsafe_allow_html=True)

# ── Main content ─────────────────────────────────────────────────
st.markdown(f"""
<div class="sg-hero" id="hero">
    <h1>{IC["sparkles"]} TravelGenie</h1>
    <p>AI-Powered Intelligent Travel Planner</p>
    <div style="margin-top:4px;display:flex;justify-content:center;gap:.3rem;flex-wrap:wrap;">
        <span class="sg-badge">{IC["zap"]} Multi-Agent</span>
        <span class="sg-badge">{IC["globe"]} Real-Time</span>
        <span class="sg-badge">{IC["shield"]} Secure</span>
    </div>
</div>
""", unsafe_allow_html=True)

form_col, content_col = st.columns([1, 2], gap="small")

# ── Left: Form (sticky via CSS) ──────────────────────────────────
with form_col:
    st.markdown(f'<div id="planner">', unsafe_allow_html=True)
    st.markdown(f'<div class="sg-s" style="padding:.5rem .6rem;"><div class="sg-st">{IC["compass"]} Trip Details</div></div>', unsafe_allow_html=True)

    destination = st.text_input("Destination", placeholder="e.g., Paris, France", label_visibility="collapsed")

    c1, c2 = st.columns(2)
    with c1:
        budget = st.number_input("Budget", min_value=100, max_value=1000000, value=2000, step=100)
    with c2:
        num_days = st.number_input("Days", min_value=1, max_value=30, value=5, step=1)

    c3, c4 = st.columns(2)
    with c3:
        num_travelers = st.number_input("Travelers", min_value=1, max_value=20, value=1, step=1)
    with c4:
        travel_dates = st.text_input("Dates", placeholder="2025-06-15")

    st.markdown(f'<div style="margin-top:2px;"><div class="sg-st" style="font-size:.82rem;">{IC["sparkles"]} Preferences</div></div>', unsafe_allow_html=True)

    interests = st.multiselect("Interests", ["sightseeing","culture","food","adventure","relaxation","shopping","nightlife","nature","history","art","photography"], default=["sightseeing","culture","food"])
    food_preferences = st.multiselect("Food", ["local cuisine","vegetarian","vegan","seafood","italian","asian","mexican","indian","fast food","fine dining"], default=["local cuisine"])

    c5, c6 = st.columns(2)
    with c5:
        transportation = st.selectbox("Transport", ["public_transport","walking","driving","bicycling"], format_func=lambda x: x.replace("_"," ").title())
    with c6:
        accommodation = st.selectbox("Stay", ["mid_range","budget","luxury","hostel","airbnb"], format_func=lambda x: x.replace("_"," ").title())

    special_requirements = st.text_area("Special Requirements", placeholder="wheelchair, dietary restrictions...", height=50)
    generate_btn = st.button("Generate Itinerary", type="primary", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ── Right: Scrollable content ────────────────────────────────────
with content_col:
    if generate_btn and destination:
        prog = st.empty()
        with prog.container():
            st.markdown(f"""
            <div class="sg-s" style="text-align:center;padding:.6rem;">
                <div style="font-size:.95rem;margin-bottom:2px;">{IC["sparkles"]}</div>
                <div style="font-size:.85rem;font-weight:700;color:var(--text-primary);">Planning your trip...</div>
                <div class="sg-pg"><div class="sg-pf" style="width:30%;"></div></div>
            </div>
            """, unsafe_allow_html=True)
            for pct, msg in [(20,"Initializing..."),(40,"Weather..."),(55,"Attractions..."),(70,"Itinerary..."),(85,"Budget..."),(95,"Finalizing...")]:
                time.sleep(0.2)
                st.markdown(f"""
                <div class="sg-s" style="text-align:center;padding:.6rem;">
                    <div style="font-size:.85rem;font-weight:700;color:var(--text-primary);">Planning your trip...</div>
                    <div class="sg-pg"><div class="sg-pf" style="width:{pct}%;"></div></div>
                    <div style="font-size:.62rem;color:var(--text-muted);margin-top:2px;">{msg}</div>
                </div>
                """, unsafe_allow_html=True)
        try:
            payload = {
                "destination": destination, "budget": budget, "num_days": num_days,
                "travel_dates": travel_dates or None, "num_travelers": num_travelers,
                "interests": interests, "food_preferences": food_preferences,
                "transportation": transportation, "accommodation": accommodation,
                "special_requirements": special_requirements,
            }
            resp = requests.post(f"{api_url}/api/v1/plan-trip", json=payload, timeout=120)
            if resp.status_code == 200:
                st.session_state.itinerary = resp.json()
                st.session_state.trip_id = st.session_state.itinerary.get("trip_id")
                st.rerun()
            else:
                st.error(f"Error: {resp.status_code}")
        except requests.exceptions.ConnectionError:
            st.error("Backend not running.")
        except Exception as e:
            st.error(str(e))
        prog.empty()

    if "itinerary" in st.session_state:
        itin = st.session_state.itinerary.get("itinerary", {})
        trip_id = st.session_state.get("trip_id", "")
        plans = itin.get("daily_plans", [])
        total_acts = sum(len(d.get("activities",[])) for d in plans if isinstance(d, dict))

        # ── Sticky summary ───────────────────────────────────────
        st.markdown(f"""
        <div class="sg-sticky" id="weather">
            <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin-bottom:6px;">
                <div class="sg-stat"><div class="sg-si c1">{IC["calendar"]}</div><div class="sg-sv">{itin.get('num_days',0)}</div><div class="sg-sl">Days</div></div>
                <div class="sg-stat"><div class="sg-si c2">{IC["wallet"]}</div><div class="sg-sv">${itin.get('total_budget',0):,.0f}</div><div class="sg-sl">Budget</div></div>
                <div class="sg-stat"><div class="sg-si c3">{IC["users"]}</div><div class="sg-sv">{itin.get('num_travelers',1)}</div><div class="sg-sl">Travelers</div></div>
                <div class="sg-stat"><div class="sg-si c4">{IC["compass"]}</div><div class="sg-sv">{total_acts}</div><div class="sg-sl">Activities</div></div>
            </div>
        """, unsafe_allow_html=True)
        if itin.get("overview"):
            st.markdown(f'<div style="margin-bottom:0;"><div class="sg-st" style="font-size:.72rem;margin-bottom:.15rem;">{IC["info"]} Overview</div><div style="color:var(--text-secondary);font-size:.7rem;line-height:1.3;">{itin["overview"]}</div></div>', unsafe_allow_html=True)
        if itin.get("weather_summary"):
            st.markdown(f'<div style="margin-top:.25rem;"><div class="sg-st" style="font-size:.72rem;margin-bottom:.15rem;">{IC["cloud"]} Weather</div><div style="color:var(--text-secondary);font-size:.7rem;line-height:1.3;">{itin["weather_summary"]}</div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # ── Itinerary ────────────────────────────────────────────
        st.markdown(f'<div class="sg-s" id="itinerary"><div class="sg-st">{IC["calendar"]} Daily Itinerary</div></div>', unsafe_allow_html=True)
        for day in plans:
            if not isinstance(day, dict): continue
            dn = day.get("day_number",0)
            th = day.get("theme",f"Day {dn}")
            st.markdown(f'<div class="sg-day"><div class="sg-dn">{dn}</div><div style="font-weight:700;color:var(--text-primary);font-size:.78rem;">{th}</div></div>', unsafe_allow_html=True)
            for act in day.get("activities",[]):
                if not isinstance(act, dict): continue
                ts=act.get("time","TBD"); ti=act.get("title","Activity"); de=act.get("description","")
                co=act.get("estimated_cost",0); ca=act.get("category","sightseeing"); du=act.get("duration_hours",1)
                cc={"sightseeing":"p","food":"s","shopping":"w","culture":"p","nature":"s","adventure":"d","relaxation":"p"}.get(ca,"p")
                st.markdown(f"""
                <div class="sg-tl">
                    <div class="sg-tt">{ts}</div>
                    <div class="sg-tb">
                        <div class="sg-ti">{ti}</div>
                        <div class="sg-td">{de}</div>
                        <div class="sg-tm">
                            <span class="sg-b {cc}">{ca.title()}</span>
                            <span class="sg-b s">${co:.0f}</span>
                            <span class="sg-b w">{du}h</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        # ── Budget ───────────────────────────────────────────────
        st.markdown(f'<div class="sg-s" id="budget"><div class="sg-st">{IC["wallet"]} Budget Breakdown</div></div>', unsafe_allow_html=True)
        bd = itin.get("budget_breakdown", {})
        if isinstance(bd, dict):
            for lbl, key in [(f"{IC['hotel']} Accommodation","accommodation"),(f"{IC['route']} Transportation","transportation"),(f"{IC['restaurant']} Food","food"),(f"{IC['compass']} Activities","activities"),(f"{IC['bookmark']} Shopping","shopping"),(f"{IC['alert_circle']} Emergency","emergency")]:
                v = bd.get(key,0)
                st.markdown(f'<div class="sg-br"><span class="sg-bl">{lbl}</span><span class="sg-bv">${v:,.0f}</span></div>', unsafe_allow_html=True)
            st.markdown(f"""
            <div class="sg-bt"><span style="font-weight:700;color:var(--text-primary);">Total</span><span style="font-weight:800;color:var(--accent);font-size:.85rem;">${bd.get('total',0):,.0f}</span></div>
            <div class="sg-br" style="border:none;"><span class="sg-bl" style="font-size:.75rem;">Per Person</span><span class="sg-bv" style="font-size:.78rem;">${bd.get('per_person',0):,.0f}</span></div>
            """, unsafe_allow_html=True)

        # ── Packing ──────────────────────────────────────────────
        st.markdown(f'<div class="sg-s" id="recommendations"><div class="sg-st">{IC["backpack"]} Packing Checklist</div></div>', unsafe_allow_html=True)
        packing = itin.get("packing_checklist", {})
        if isinstance(packing, dict) and packing:
            has_items = any(isinstance(v, list) and v for v in packing.values())
            if has_items:
                ci = {"clothing":"👗","toiletries":"🧴","electronics":"📱","documents":"📄","miscellaneous":"🎒"}
                for cat, items in packing.items():
                    if isinstance(items, list) and items:
                        with st.expander(f"{ci.get(cat,'📦')} {cat.title()} ({len(items)})", expanded=(cat=="documents")):
                            for item in items:
                                st.checkbox(str(item), key=f"pk_{cat}_{item}_{trip_id}")

        # ── Emergency ────────────────────────────────────────────
        st.markdown(f'<div class="sg-s"><div class="sg-st">{IC["alert_circle"]} Emergency Contacts</div></div>', unsafe_allow_html=True)
        emergency = itin.get("emergency_contacts", [])
        if isinstance(emergency, list) and emergency:
            fc = emergency[0] if isinstance(emergency[0], dict) else {}
            cn, fl = fc.get("country",""), fc.get("flag","")
            if cn:
                hdr = f"Emergency Numbers for {fl} {cn}" if fl else f"Emergency Numbers for {cn}"
                st.markdown(f'<div style="font-weight:700;color:var(--text-primary);font-size:.82rem;margin-bottom:.4rem;">{hdr}</div>', unsafe_allow_html=True)
            for c in emergency:
                if isinstance(c, dict):
                    st.markdown(f"""
                    <div class="sg-em">
                        <div style="display:flex;justify-content:space-between;align-items:center;">
                            <span style="font-weight:600;color:var(--text-primary);font-size:.72rem;">{c.get("service","Emergency")}</span>
                            <span style="font-weight:800;color:var(--danger);font-size:.8rem;">{c.get("number","N/A")}</span>
                        </div>
                        <div style="font-size:.62rem;color:var(--text-muted);margin-top:1px;">{c.get("description","")}</div>
                    </div>
                    """, unsafe_allow_html=True)

        # ── Tips ─────────────────────────────────────────────────
        st.markdown(f'<div class="sg-s"><div class="sg-st">{IC["lightbulb"]} Local Tips</div></div>', unsafe_allow_html=True)
        tips = itin.get("local_tips", [])
        if isinstance(tips, list) and tips:
            for tip in tips:
                if isinstance(tip, dict):
                    imp=tip.get("importance","medium"); cls="w" if imp=="high" else "i" if imp=="medium" else ""
                    cat=tip.get("category","General"); tx=tip.get("tip","")
                    if tx:
                        st.markdown(f"""
                        <div class="sg-tip {cls}">
                            <div style="font-weight:600;color:var(--text-primary);font-size:.72rem;margin-bottom:1px;">{cat}</div>
                            <div style="color:var(--text-secondary);font-size:.68rem;line-height:1.3;">{tx}</div>
                        </div>
                        """, unsafe_allow_html=True)

        # ── Export ───────────────────────────────────────────────
        st.markdown(f'<div class="sg-s" id="exports"><div class="sg-st">{IC["download"]} Export Your Trip</div></div>', unsafe_allow_html=True)
        ec1, ec2, ec3 = st.columns(3)
        with ec1:
            st.markdown(f'<div class="sg-ex"><div class="sg-exi">{IC["file_text"]}</div><div style="font-weight:700;color:var(--text-primary);font-size:.75rem;">PDF</div><div style="font-size:.62rem;color:var(--text-muted);">Printable</div></div>', unsafe_allow_html=True)
            if st.button("Export PDF", use_container_width=True, key="bp"):
                try:
                    r = requests.get(f"{api_url}/api/v1/export/{trip_id}/pdf", timeout=60)
                    if r.status_code == 200:
                        st.download_button("Download PDF", data=r.content, file_name=f"travelgenie-{trip_id}.pdf", mime="application/pdf", key="dp")
                except Exception as e:
                    st.error(str(e))
        with ec2:
            st.markdown(f'<div class="sg-ex"><div class="sg-exi">{IC["file_text"]}</div><div style="font-weight:700;color:var(--text-primary);font-size:.75rem;">Markdown</div><div style="font-size:.62rem;color:var(--text-muted);">Text</div></div>', unsafe_allow_html=True)
            if st.button("Export MD", use_container_width=True, key="bm"):
                try:
                    r = requests.get(f"{api_url}/api/v1/export/{trip_id}/markdown", timeout=60)
                    if r.status_code == 200:
                        st.download_button("Download MD", data=r.text, file_name=f"travelgenie-{trip_id}.md", mime="text/markdown", key="dm")
                except Exception as e:
                    st.error(str(e))
        with ec3:
            st.markdown(f'<div class="sg-ex"><div class="sg-exi">{IC["file_text"]}</div><div style="font-weight:700;color:var(--text-primary);font-size:.75rem;">JSON</div><div style="font-size:.62rem;color:var(--text-muted);">Data</div></div>', unsafe_allow_html=True)
            if st.button("Export JSON", use_container_width=True, key="bj"):
                try:
                    r = requests.get(f"{api_url}/api/v1/export/{trip_id}/json", timeout=60)
                    if r.status_code == 200:
                        st.download_button("Download JSON", data=r.text, file_name=f"travelgenie-{trip_id}.json", mime="application/json", key="dj")
                except Exception as e:
                    st.error(str(e))

    elif generate_btn and not destination:
        st.warning("Enter a destination.")

    elif "itinerary" not in st.session_state:
        st.markdown(f"""
        <div class="sg-empty">
            <div class="sg-ei">{IC["plane"]}</div>
            <h2 style="font-size:1rem;font-weight:800;color:var(--text-primary);margin-bottom:.2rem;">Start Planning Your Next Adventure</h2>
            <p style="color:var(--text-secondary);font-size:.75rem;max-width:380px;margin:0 auto .5rem;line-height:1.3;">
                Fill in your trip details and let TravelGenie's AI agents create a personalized itinerary.
            </p>
        </div>
        """, unsafe_allow_html=True)
        fc1, fc2, fc3 = st.columns(3)
        for i, (ic, ti, de) in enumerate([
            (f"{IC['sparkles']}","Multi-Agent","5 specialized AI agents"),
            (f"{IC['globe']}","Real Data","Live weather & places"),
            (f"{IC['shield']}","Secure","Input validation & security"),
        ]):
            with [fc1,fc2,fc3][i]:
                st.markdown(f"""
                <div class="sg-stat" style="text-align:left;padding:.5rem .6rem;">
                    <div class="sg-si c1" style="margin:0 0 .2rem;">{ic}</div>
                    <div style="font-weight:700;color:var(--text-primary);font-size:.75rem;margin-bottom:1px;">{ti}</div>
                    <div style="color:var(--text-secondary);font-size:.65rem;line-height:1.25;">{de}</div>
                </div>
                """, unsafe_allow_html=True)

# ── Navigation JS (Intersection Observer + smooth scroll) ─────────
components.html("""<script>
(function(){
    var sections=['hero','planner','itinerary','budget','weather','recommendations','exports'];
    var navItems=document.querySelectorAll('.sg-nav[data-section]');
    var observer=new IntersectionObserver(function(entries){
        entries.forEach(function(e){
            if(e.isIntersecting){
                var id=e.target.id;
                navItems.forEach(function(n){
                    n.classList.toggle('active',n.getAttribute('data-section')===id);
                });
            }
        });
    },{rootMargin:'-10% 0px -70% 0px',threshold:0});
    sections.forEach(function(id){
        var el=document.getElementById(id);
        if(el)observer.observe(el);
    });
    navItems.forEach(function(n){
        n.addEventListener('click',function(e){
            e.preventDefault();
            var t=document.getElementById(n.getAttribute('data-section'));
            if(t)t.scrollIntoView({behavior:'smooth',block:'start'});
        });
    });
})();
</script>""", height=0, width=0)
