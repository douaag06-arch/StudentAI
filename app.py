from pathlib import Path
import base64
import html
import importlib
import json
import os
import uuid
from datetime import datetime, timedelta, timezone
from time import perf_counter


import streamlit as st
import re
import unicodedata

# =========================================================
# Configuration  (Streamlit >= 1.43 : chat_input avec fichiers)
# =========================================================
st.set_page_config(
    page_title="StudentAI",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
LOGO_PATH = ASSETS_DIR / "owl_logo.png"
HERO_PATH = ASSETS_DIR / "owl_hero.png"

USER_NAME = "Douaa Guetteni"
USER_ROLE = "Étudiante"
WEEKLY_GOAL = 10  # activités visées par semaine (questions, résumés, quiz)

PAGES = {
    "Accueil": ":material/home:",
    "Mes cours": ":material/menu_book:",
    "Assistant IA": ":material/auto_awesome:",
    "Progression": ":material/bar_chart:",
    "Bibliothèque": ":material/local_library:",
    "Analyse Data Science": ":material/science:",
}
DS_DEFAULT_K = 3   # Analyse Data Science : nombre de passages comparés par défaut

# =========================================================
# Design — bleu pastel / blanc / marine
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&family=Poppins:wght@500;600;700&display=swap');

:root{
  --fb:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif;
  --fh:'Poppins','Inter',system-ui,sans-serif;
  --ease:cubic-bezier(.22,1,.36,1);
  --page:#F4F7FD; --white:#FFFFFF; --soft:#F6F9FF;
  --blue:#2563EB; --blue-2:#4F8BF5; --blue-light:#E3ECFD; --blue-50:#EEF4FF;
  --navy:#0F2148; --text:#1F3256; --muted:#64748B; --line:#E4EAF4;
  --green:#16A34A; --green-soft:#E7F7EC; --purple:#7C3AED; --purple-soft:#F1EBFE;
  --orange:#EA580C; --orange-soft:#FFF1E7; --gold:#F5B544;
  --shadow-sm:0 1px 2px rgba(15,33,72,.04), 0 2px 8px rgba(15,33,72,.04);
  --shadow:0 1px 3px rgba(15,33,72,.04), 0 8px 24px rgba(15,33,72,.06);
}
html, body, .stApp, input, textarea, button, select,
[data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"], [data-testid="stWidgetLabel"]{
  font-family:var(--fb) !important;
  font-feature-settings:'cv11','ss01','ss03';
  -webkit-font-smoothing:antialiased; -moz-osx-font-smoothing:grayscale; text-rendering:optimizeLegibility;
}
.stApp{
  background:
    radial-gradient(1200px 500px at 85% -10%, #E6EEFF 0%, rgba(230,238,255,0) 60%),
    radial-gradient(900px 500px at 10% 110%, #EEF3FF 0%, rgba(238,243,255,0) 60%),
    var(--page);
  color:var(--text);
}
/* masque la barre Streamlit (Deploy, menu) mais garde le bouton de la barre latérale */
header[data-testid="stHeader"]{background:transparent;}
.stAppDeployButton, [data-testid="stMainMenu"], [data-testid="stDecoration"], [data-testid="stStatusWidget"]{display:none !important;}
/* bouton pour rouvrir la barre latérale : toujours visible */
[data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"]{
  display:flex !important;visibility:visible !important;opacity:1 !important;z-index:1000000 !important;}
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapsedControl"] button{
  background:#fff !important;border:1px solid var(--line) !important;border-radius:12px !important;box-shadow:var(--shadow-sm);color:var(--blue) !important;}
.block-container{max-width:1440px;padding-top:1.4rem;padding-bottom:1.2rem;}
h1,h2,h3,h4{font-family:var(--fh) !important;color:var(--navy) !important;letter-spacing:-.015em;font-weight:700 !important;}
[data-testid="stCaptionContainer"]{color:var(--muted) !important;}

/* ---------- Barre latérale ---------- */
[data-testid="stSidebar"]{background:linear-gradient(180deg,#F5F8FF 0%,#EDF2FC 100%);border-right:1px solid #E1E8F5;}
[data-testid="stSidebar"] > div:first-child{padding-top:.4rem;}
[data-testid="stSidebarHeader"]{height:2.2rem;padding:.4rem .6rem 0;}
.brand{text-align:center;padding:0 .3rem 1.1rem;}
.brand img{width:104px;height:104px;object-fit:contain;filter:drop-shadow(0 6px 10px rgba(37,99,235,.12));}
.brand-name{font:700 1.5rem var(--fh);color:var(--navy);margin-top:-.15rem;letter-spacing:-.03em;}
.brand-name span{color:var(--blue);}
.brand-caption{color:var(--muted);font-size:.76rem;font-weight:500;letter-spacing:.02em;}
/* Menu : lignes cliquables, aucun rond ni bouton (anciennes et nouvelles versions de Streamlit) */
[data-testid="stSidebar"] .stRadio > label, [data-testid="stSidebar"] .stRadio [data-testid="stWidgetLabel"]{display:none !important;}
[data-testid="stSidebar"] [data-testid="stElementContainer"]:has(.stRadio),
[data-testid="stSidebar"] .stRadio, [data-testid="stSidebar"] .stRadio > div{width:100% !important;}
[data-testid="stSidebar"] [role="radiogroup"]{gap:.15rem;width:100%;display:flex;flex-direction:column;align-items:stretch;}
[data-testid="stSidebar"] [role="radiogroup"] label,
[data-testid="stSidebar"] [data-testid="stRadioOption"]{
  border-radius:12px;padding:.55rem .9rem !important;margin:0 !important;width:100% !important;max-width:none !important;cursor:pointer;
  transition:background .15s ease, color .15s ease;box-sizing:border-box;}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child:not([data-testid]),
[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child,
[data-testid="stSidebar"] [role="radiogroup"] input{display:none !important;}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div{gap:0 !important;padding-left:0 !important;}
[data-testid="stSidebar"] [data-baseweb="radio"] > div:last-child{padding-left:0 !important;}
[data-testid="stSidebar"] [role="radiogroup"] p{color:#334766 !important;font-size:.94rem !important;font-weight:600;display:flex;align-items:center;gap:.75rem;}
[data-testid="stSidebar"] [role="radiogroup"] [data-testid="stIconMaterial"], [data-testid="stSidebar"] [role="radiogroup"] p > span[role="img"]{color:#5B6B85;font-size:1.3rem !important;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:rgba(255,255,255,.75);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked),
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"]{background:#DCE7FC;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p{color:var(--navy) !important;font-weight:700;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) span[role="img"]{color:var(--blue) !important;}
.side-sep{height:1px;background:#DDE5F3;margin:1.1rem .2rem;}
.side-motivation{border-radius:16px;padding:1rem;background:linear-gradient(160deg,#FFFFFF 0%,#E2ECFD 100%);border:1px solid #DCE6F8;display:flex;gap:.75rem;align-items:center;color:var(--navy);font-size:.84rem;font-weight:600;line-height:1.4;position:relative;overflow:hidden;}
.side-motivation:after{content:"";position:absolute;left:-15%;right:-15%;bottom:-26px;height:48px;border-radius:50%;background:rgba(79,139,245,.18);}
.side-motivation .cap{font-size:1.8rem;}
.user-card{display:flex;align-items:center;gap:.7rem;padding:.9rem .3rem .2rem;margin-top:1rem;border-top:1px solid #DDE5F3;}
.avatar{width:40px;height:40px;border-radius:50%;background:linear-gradient(140deg,#4F8BF5,#2563EB);color:#fff;display:flex;align-items:center;justify-content:center;font:600 .88rem var(--fh);flex:none;box-shadow:0 4px 10px rgba(37,99,235,.25);}
.user-card .name{font-weight:700;font-size:.88rem;color:var(--navy);}
.user-card .role{font-size:.76rem;color:var(--muted);}
.user-card .out{margin-left:auto;color:#5B6B85;}

/* ---------- Transitions ---------- */
/* ouverture / fermeture fluide de la barre latérale */
section[data-testid="stSidebar"]{
  transition:transform .42s var(--ease), min-width .42s var(--ease), max-width .42s var(--ease),
             width .42s var(--ease), margin .42s var(--ease), box-shadow .3s ease !important;
  will-change:transform;}
section[data-testid="stSidebar"][aria-expanded="true"]{box-shadow:6px 0 24px rgba(15,33,72,.05);}
section[data-testid="stSidebar"] > div{transition:opacity .3s ease .05s;}
section[data-testid="stSidebar"][aria-expanded="false"] > div{opacity:0;}
[data-testid="stMain"], .stMain{transition:margin .42s var(--ease), padding .42s var(--ease), width .42s var(--ease);}
[data-testid="stSidebarCollapseButton"] button, [data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapsedControl"] button{transition:transform .2s var(--ease), background .2s ease;}
[data-testid="stSidebarCollapseButton"] button:hover, [data-testid="stExpandSidebarButton"]:hover,
[data-testid="stSidebarCollapsedControl"] button:hover{transform:scale(1.08);background:var(--blue-50) !important;}
/* menu : survol doux, petite barre bleue sur la page active */
[data-testid="stSidebar"] [role="radiogroup"] label{position:relative;transition:background .22s ease, transform .22s var(--ease);}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{transform:translateX(3px);}
[data-testid="stSidebar"] [role="radiogroup"] label::before{content:"";position:absolute;left:0;top:22%;bottom:22%;width:3px;border-radius:3px;background:var(--blue);transform:scaleY(0);transition:transform .25s var(--ease);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked)::before,
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"]::before{transform:scaleY(1);}
[data-testid="stSidebar"] [role="radiogroup"] span[role="img"]{transition:color .2s ease, transform .22s var(--ease);}
[data-testid="stSidebar"] [role="radiogroup"] label:hover span[role="img"]{color:var(--blue) !important;transform:scale(1.08);}
/* contenu : apparition douce à chaque changement de page */
@keyframes sa-rise{from{opacity:0;transform:translateY(8px);}to{opacity:1;transform:none;}}
.st-key-hero, .st-key-assistant, [class*="st-key-panel_"], [class*="st-key-tile_"], .page-head, .empty, .section-title{
  animation:sa-rise .45s var(--ease) both;}
[class*="st-key-tile_"]{animation-delay:.05s;} [class*="st-key-panel_"]{animation-delay:.08s;}
@media (prefers-reduced-motion: reduce){
  *{animation:none !important;transition:none !important;}
}

/* ---------- Barre du haut ---------- */
.st-key-topbar{margin-bottom:.4rem;}
.st-key-topbar [data-testid="stTextInput"] input{border-radius:999px !important;background:#fff !important;padding:.7rem 1.2rem !important;font-size:.92rem !important;}
.st-key-topbar [data-testid="stTextInput"] > div > div{border-radius:999px !important;border:1px solid var(--line) !important;box-shadow:var(--shadow-sm);background:#fff !important;}

/* ---------- Bannière ---------- */
.st-key-hero{background:linear-gradient(110deg,#DCE9FF 0%,#E8F0FF 50%,#D6E5FF 100%);border:1px solid #D3E1F8;border-radius:24px;padding:1.7rem 2.2rem 1.2rem;position:relative;overflow:hidden;box-shadow:var(--shadow);}
.st-key-hero:before{content:"";position:absolute;right:-90px;top:-110px;width:340px;height:340px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.65),rgba(255,255,255,0) 70%);}
.st-key-hero:after{content:"";position:absolute;left:38%;right:-10%;bottom:-70px;height:140px;border-radius:50%;background:rgba(255,255,255,.45);}
.st-key-hero > div{position:relative;z-index:1;}
.hero-title{font:700 clamp(1.9rem,2.7vw,2.45rem) var(--fh);color:var(--navy);letter-spacing:-.025em;line-height:1.1;white-space:nowrap;}
.hero-sub{font:600 1.25rem var(--fh);color:var(--navy);margin-top:.3rem;letter-spacing:-.01em;}
.hero-sub span{color:var(--blue);}
.hero-desc{color:#475B7C;font-size:.98rem;margin:.6rem 0 1rem;max-width:330px;line-height:1.55;}
.hero-img{display:flex;justify-content:center;align-items:flex-end;position:relative;}
.hero-img img{height:215px;width:auto;object-fit:contain;filter:drop-shadow(0 12px 18px rgba(15,33,72,.14));position:relative;z-index:1;}
.hero-img svg.leaves{position:absolute;bottom:0;left:50%;transform:translateX(-50%);width:340px;height:auto;}
.st-key-hero .stButton button[kind="primary"]{border-radius:999px !important;padding:.6rem 1.4rem !important;background:linear-gradient(100deg,#1D4ED8,#2563EB) !important;}
.page-head{display:flex;align-items:center;gap:1rem;justify-content:space-between;background:linear-gradient(110deg,#DCE9FF,#EDF3FF);border:1px solid #D3E1F8;border-radius:20px;padding:1rem 1.5rem;box-shadow:var(--shadow-sm);}
.page-head h2{margin:0;font-size:1.5rem;}
.page-head p{margin:.15rem 0 0;color:#475B7C;font-size:.93rem;}
.page-head img{height:76px;width:auto;}

/* ---------- Titres de section ---------- */
.section-title{display:flex;align-items:center;gap:.5rem;font:700 1.1rem var(--fh);color:var(--navy);margin:1.4rem 0 .7rem;letter-spacing:-.01em;}
.section-title .more{margin-left:auto;font-size:.82rem;font-weight:700;color:var(--blue);}

/* ---------- Cartes cliquables en entier ---------- */
[class*="st-key-tile_"]{position:relative;border-radius:18px;padding:1rem 1.05rem;border:1px solid var(--line);background:#fff;box-shadow:var(--shadow-sm);transition:transform .18s ease,box-shadow .18s ease;min-height:128px;}
[class*="st-key-tile_"]:hover{transform:translateY(-2px);box-shadow:0 12px 28px rgba(15,33,72,.10);}
[class*="st-key-tile_"] [data-testid="stElementContainer"]:has(.stButton){position:absolute;inset:0;z-index:3;margin:0;}
[class*="st-key-tile_"] .stButton, [class*="st-key-tile_"] .stButton button{width:100%;height:100%;}
[class*="st-key-tile_"] .stButton button{opacity:0;cursor:pointer;}
[class*="st-key-tile_"]:has(button:focus-visible){outline:3px solid var(--blue);outline-offset:2px;}
.st-key-tile_resume{background:linear-gradient(160deg,#F3F7FF,#E6EEFF);border-color:#DCE6FA;}
.st-key-tile_quiz{background:linear-gradient(160deg,#F7F3FF,#EEE6FE);border-color:#E7DDFB;}
.st-key-tile_chat{background:linear-gradient(160deg,#F2FBF4,#E3F5E8);border-color:#D7EEDD;}
.st-key-tile_prog{background:linear-gradient(160deg,#FFF7F1,#FFEBDD);border-color:#FBE0CC;}
.tile-ic{width:40px;height:40px;border-radius:12px;display:flex;align-items:center;justify-content:center;background:#fff;box-shadow:var(--shadow-sm);}
.tile-top{display:flex;align-items:center;justify-content:space-between;margin-bottom:.75rem;}
.tile-title{font:700 .98rem var(--fh);color:var(--navy);}
.tile-desc{font-size:.8rem;color:var(--muted);margin-top:.15rem;line-height:1.4;}
.chev{width:28px;height:28px;border-radius:50%;background:#fff;display:inline-flex;align-items:center;justify-content:center;color:var(--navy);margin-left:auto;flex:none;box-shadow:var(--shadow-sm);}

/* ---------- Panneaux ---------- */
[class*="st-key-panel_"]{background:#fff;border:1px solid var(--line);border-radius:20px;padding:1.05rem 1.15rem;box-shadow:var(--shadow);}
.panel-title{display:flex;gap:.5rem;align-items:center;font:700 1rem var(--fh);color:var(--navy);margin-bottom:.5rem;}
.ring-wrap{display:flex;flex-direction:column;align-items:center;gap:.3rem;}
.ring-label{font:700 26px var(--fh);fill:var(--navy);}
.ring-sub{font:600 10.5px var(--fb);fill:var(--muted);}
.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.5rem;margin-top:.7rem;}
.stat{background:var(--soft);border:1px solid var(--line);border-radius:14px;padding:.65rem .3rem;text-align:center;}
.stat .v{font:700 1.15rem var(--fh);color:var(--navy);}
.stat .l{font-size:.68rem;color:var(--muted);font-weight:600;white-space:nowrap;}
.act{display:flex;gap:.7rem;align-items:flex-start;padding:.55rem 0;border-bottom:1px solid var(--line);}
.act:last-child{border-bottom:0;}
.act-ic{width:34px;height:34px;border-radius:10px;display:flex;align-items:center;justify-content:center;flex:none;}
.act .t{font-weight:700;font-size:.86rem;color:var(--navy);}
.act .s{font-size:.76rem;color:var(--muted);}
.tone-blue{background:var(--blue-light);color:var(--blue);} .tone-green{background:var(--green-soft);color:var(--green);}
.tone-purple{background:var(--purple-soft);color:var(--purple);} .tone-orange{background:var(--orange-soft);color:var(--orange);}
.cheer{border-radius:18px;padding:.95rem 1.05rem;background:linear-gradient(160deg,#FFFFFF,#E2ECFD);border:1px solid #DCE6F8;display:flex;align-items:center;gap:.6rem;font-weight:700;color:var(--navy);margin-top:.8rem;font-size:.92rem;}

/* Cours */
[class*="st-key-tile_course"]{min-height:0;padding:.8rem 1rem;}
.course{display:flex;align-items:center;gap:1rem;}
.course-thumb{width:96px;height:62px;border-radius:12px;background:linear-gradient(160deg,#E3ECFD,#CFE0FB);display:flex;align-items:center;justify-content:center;flex:none;overflow:hidden;}
.course-name{font:700 1rem var(--fh);color:var(--navy);}
.course-meta{font-size:.8rem;color:var(--muted);margin-top:.1rem;}
.play{width:44px;height:44px;border-radius:50%;background:var(--blue-light);color:var(--blue);display:flex;align-items:center;justify-content:center;flex:none;margin-left:auto;}
.empty{border:1px dashed #C7D6EE;border-radius:18px;padding:1.1rem 1.3rem;color:var(--muted);background:rgba(255,255,255,.8);display:flex;align-items:center;gap:1rem;font-size:.92rem;}
.empty b{color:var(--navy);display:block;font-size:.98rem;}

/* ---------- Assistant : vue unique ---------- */
.st-key-assistant{background:#fff;border:1px solid var(--line);border-radius:22px;padding:1rem 1.2rem .6rem;box-shadow:var(--shadow);}
.as-head{display:flex;align-items:center;gap:.8rem;flex-wrap:wrap;}
.as-head img{width:46px;height:46px;object-fit:contain;}
.as-head h2{margin:0;font-size:1.3rem;}
.as-head > div{flex:1;min-width:240px;}
[data-testid="stChatMessage"] p{font-size:.95rem;line-height:1.6;}
.as-head .hint{color:var(--muted);font-size:.84rem;}
.badge{display:inline-flex;align-items:center;gap:.35rem;padding:.35rem .8rem;border-radius:999px;background:var(--blue-light);color:var(--blue);font-weight:700;font-size:.82rem;margin-left:auto;}
.badge.off{background:var(--soft);color:var(--muted);border:1px solid var(--line);}
.st-key-chat_box{background:var(--soft);border:1px solid var(--line) !important;border-radius:16px;}
.st-key-assistant [data-testid="stPills"] button, .st-key-assistant [data-testid="stButtonGroup"] button{border-radius:999px !important;font-weight:600 !important;padding:.35rem .95rem !important;}
.st-key-assistant [data-testid="stChatInput"]{border:1px solid var(--line);border-radius:16px !important;background:#fff;}
[data-testid="stChatMessage"]{background:#fff;border:1px solid var(--line);border-radius:14px;padding:.75rem .9rem;box-shadow:var(--shadow-sm);}
.st-key-course_pick [role="radiogroup"] label, .st-key-course_pick [data-testid="stRadioOption"]{border:1px solid var(--line);border-radius:12px;padding:.5rem .75rem !important;margin:0 0 .35rem !important;width:100%;background:#fff;box-sizing:border-box;}
.st-key-course_pick [role="radiogroup"] label:has(input:checked){border-color:var(--blue);background:var(--blue-50);}
.st-key-course_pick [data-testid="stElementContainer"]:has(.stRadio), .st-key-course_pick .stRadio,
.st-key-course_pick .stRadio > div, .st-key-course_pick [role="radiogroup"]{width:100% !important;}
.st-key-course_pick [role="radiogroup"] label{cursor:pointer;transition:border-color .15s ease, background .15s ease;}
.st-key-course_pick [role="radiogroup"] label:hover{border-color:#9CBCEB;}
.st-key-course_pick [data-testid="stRadioOption"] > div > div:first-child:not([data-testid]),
.st-key-course_pick [data-baseweb="radio"] > div:first-child{display:none !important;}
.tip{font-size:.84rem;color:var(--muted);margin:.5rem 0;display:flex;gap:.45rem;line-height:1.45;}

/* ---------- Widgets ---------- */
.stButton button{border-radius:12px !important;min-height:42px;border:1px solid #D8E2F0 !important;font-weight:600 !important;background:#fff !important;color:var(--blue) !important;transition:all .15s ease;}
.stButton button:hover{border-color:#9CBCEB !important;color:var(--navy) !important;}
.stButton button[kind="primary"]{background:var(--blue) !important;border:0 !important;color:#fff !important;box-shadow:0 8px 18px rgba(37,99,235,.28);}
.stButton button[kind="primary"]:hover{background:#1D4ED8 !important;color:#fff !important;}
.stTextInput input, .stTextArea textarea{border-radius:12px !important;}
[data-testid="stExpander"]{background:#fff;border:1px solid var(--line) !important;border-radius:16px !important;box-shadow:var(--shadow-sm);}
[class*="st-key-del_"] button{min-height:44px;height:44px;padding:0 !important;color:#B91C1C !important;border-color:#F1D5D5 !important;background:#fff !important;}
[class*="st-key-del_"] button:hover{background:#FEF2F2 !important;border-color:#F3A5A5 !important;color:#991B1B !important;}
.st-key-panel_history [class*="st-key-del_conv_"] button{min-height:40px;height:40px;}
.st-key-panel_history [class*="st-key-confirm_box_"]{padding:.6rem .7rem;}
[class*="st-key-confirm_box_"]{background:#FEF2F2;border:1px solid #F8CACA;border-radius:14px;padding:.8rem 1rem;margin:-.2rem 0 .4rem;animation:sa-rise .25s var(--ease) both;}
[class*="st-key-confirm_box_"] [data-testid="stMarkdownContainer"] p{color:#7F1D1D !important;font-size:.9rem;}
[class*="st-key-confirm_box_"] [class*="st-key-confirm_yes_"] button,
[class*="st-key-confirm_box_"] [class*="st-key-confirm_yes_"] button p,
[class*="st-key-confirm_box_"] [class*="st-key-confirm_yes_"] button span{color:#fff !important;}
[class*="st-key-confirm_box_"] [class*="st-key-confirm_no_"] button p{color:var(--navy) !important;}
[class*="st-key-confirm_yes_"] button{background:#DC2626 !important;color:#fff !important;border:0 !important;}
[class*="st-key-confirm_yes_"] button:hover{background:#B91C1C !important;color:#fff !important;}
/* ---------- Quiz ---------- */
.st-key-panel_quiz{padding:1.2rem 1.4rem;}
.quiz-head{display:flex;align-items:center;gap:.8rem;}
.quiz-tag{padding:.35rem .75rem;border-radius:999px;background:var(--purple-soft);color:var(--purple);font-weight:700;font-size:.82rem;white-space:nowrap;}
.quiz-title{font:700 1.15rem var(--fh);color:var(--navy);}
.quiz-sub{font-size:.82rem;color:var(--muted);}
[class*="st-key-quiz_q_"]{background:var(--soft);border:1px solid var(--line);border-radius:16px;padding:.9rem 1rem .4rem;margin-top:.6rem;}
.qq{display:flex;gap:.65rem;align-items:flex-start;font-weight:600;color:var(--navy);font-size:.98rem;line-height:1.45;}
.qq-n{width:28px;height:28px;border-radius:50%;background:var(--blue);color:#fff;display:inline-flex;align-items:center;justify-content:center;font:700 .85rem var(--fh);flex:none;}
[class*="st-key-quiz_q_"] [role="radiogroup"]{gap:.35rem;padding-left:2.3rem;}
[class*="st-key-quiz_q_"] [role="radiogroup"] label{background:#fff;border:1px solid var(--line);border-radius:12px;padding:.5rem .8rem !important;width:100%;box-sizing:border-box;cursor:pointer;transition:border-color .15s ease, background .15s ease;}
[class*="st-key-quiz_q_"] [role="radiogroup"] label:hover{border-color:#9CBCEB;}
[class*="st-key-quiz_q_"] [role="radiogroup"] label:has(input:checked){border-color:var(--blue);background:var(--blue-50);}
[class*="st-key-quiz_q_"] [data-testid="stRadioOption"][data-selected="true"] > div > div:first-child:not([data-testid]),
[class*="st-key-quiz_q_"] label:has(input:checked) [data-baseweb="radio"] > div:first-child,
[class*="st-key-quiz_q_"] [data-baseweb="radio"]:has(input:checked) > div:first-child{background-color:var(--blue) !important;border-color:var(--blue) !important;}
.quiz-progress{display:flex;justify-content:space-between;font-size:.85rem;font-weight:600;color:var(--muted);margin:.9rem 0 .35rem;}
.quiz-progress span:first-child{color:var(--navy);font:700 .95rem var(--fh);}
.quiz-bar{height:8px;border-radius:99px;background:var(--blue-50);overflow:hidden;}
.quiz-bar span{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--blue),var(--blue-2));transition:width .35s var(--ease);}
[class*="st-key-quiz_dot_"] button{min-height:34px !important;height:34px;padding:0 !important;border-radius:10px !important;font-weight:700 !important;}
[class*="st-key-quiz_dot_done_"] button{background:var(--blue-50) !important;border-color:#B9CFF7 !important;}
[class*="st-key-quiz_dot_cur_"] button{background:var(--blue) !important;color:#fff !important;border:0 !important;}
[class*="st-key-quiz_dot_cur_"] button p{color:#fff !important;}
.quiz-score{display:flex;align-items:center;gap:1.2rem;border-radius:18px;padding:1rem 1.3rem;margin:.8rem 0 .4rem;}
.quiz-score .big{font:700 2.6rem var(--fh);line-height:1;}
.quiz-score .t{font-weight:700;font-size:1.05rem;color:var(--navy);}
.quiz-score .s{font-size:.88rem;color:var(--muted);}
.tone-red{background:#FEF2F2;color:#B91C1C;}
.qr{display:flex;gap:.8rem;border-radius:14px;padding:.8rem 1rem;margin:.5rem 0;border:1px solid var(--line);background:#fff;}
.qr.ok{border-color:#BFE8CC;background:#F4FBF6;} .qr.ko{border-color:#F5CACA;background:#FFF7F7;}
.qr-n{width:28px;height:28px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:700;flex:none;color:#fff;}
.qr.ok .qr-n{background:var(--green);} .qr.ko .qr-n{background:#DC2626;}
.qr-q{font-weight:600;color:var(--navy);margin-bottom:.2rem;}
.qr-line{font-size:.88rem;color:var(--text);}
.qr-exp{font-size:.85rem;color:var(--muted);margin-top:.3rem;}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.8rem;margin-top:1rem;}
.kpi{background:#fff;border:1px solid var(--line);border-radius:18px;padding:.9rem 1rem;box-shadow:var(--shadow-sm);animation:sa-rise .45s var(--ease) both;}
.kpi-ic{width:36px;height:36px;border-radius:10px;background:var(--soft);display:flex;align-items:center;justify-content:center;margin-bottom:.5rem;}
.kpi-v{font:700 1.5rem var(--fh);color:var(--navy);line-height:1.1;}
.kpi-l{font-size:.8rem;color:var(--muted);font-weight:600;}
.bar-row{display:grid;grid-template-columns:minmax(0,2.2fr) minmax(0,3fr) 90px;gap:.8rem;align-items:center;padding:.45rem 0;}
.bar-name{font-weight:600;color:var(--navy);font-size:.9rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.bar-track{height:10px;border-radius:99px;background:var(--blue-50);overflow:hidden;}
.bar-track span{display:block;height:100%;border-radius:99px;}
.tone-green-bar{background:var(--green);} .tone-orange-bar{background:var(--orange);} .tone-red-bar{background:#DC2626;}
.bar-val{font-weight:700;color:var(--navy);font-size:.9rem;text-align:right;}
.bar-val small{color:var(--muted);font-weight:500;}
.att{display:flex;align-items:center;gap:.8rem;}
.att-score{min-width:58px;text-align:center;padding:.35rem .5rem;border-radius:10px;font:700 .95rem var(--fh);}
.att .t{font-weight:600;color:var(--navy);font-size:.9rem;} .att .s{font-size:.78rem;color:var(--muted);}
@media (max-width: 900px){ .kpis{grid-template-columns:repeat(2,minmax(0,1fr));} }
/* ---------- Analyse Data Science ---------- */
.ds-intro{display:flex;align-items:center;gap:.6rem;flex-wrap:wrap;margin:1rem 0 .2rem;}
.ds-intro .vs{font:700 .85rem var(--fh);color:var(--muted);}
.ds-note{font-size:.82rem;color:var(--muted);margin-left:auto;}
.m-badge{display:inline-flex;align-items:center;gap:.3rem;padding:.25rem .65rem;border-radius:999px;font-weight:700;font-size:.78rem;margin-right:.3rem;white-space:nowrap;}
.m-tfidf{background:var(--orange-soft);color:#C2410C;} .m-emb{background:var(--blue-light);color:var(--blue);}
.ds-kpis{margin-top:.6rem;} .ds-kpis .kpi{padding:.7rem .9rem;} .ds-kpis .kpi-v{font-size:1.25rem;}
.ds-q{display:flex;align-items:center;gap:.6rem;padding:.45rem .2rem;border-bottom:1px solid var(--line);font-size:.92rem;color:var(--navy);}
.ds-q-n{font:700 .78rem var(--fh);color:#fff;background:var(--navy);border-radius:8px;padding:.15rem .45rem;}
.ds-q-rel{margin-left:auto;font-size:.76rem;color:var(--muted);white-space:nowrap;}
.ds-chunk{background:var(--soft);border:1px solid var(--line);border-radius:12px;padding:.6rem .8rem;font-size:.86rem;line-height:1.5;color:var(--text);margin-bottom:.5rem;}
.ds-chunk-head{font-weight:700;color:var(--navy);font-size:.8rem;margin-bottom:.3rem;display:flex;flex-wrap:wrap;gap:.3rem;align-items:center;}
.ds-methods{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem;margin:.2rem 0 .4rem;}
.ds-method{padding:1rem 1.1rem;}
.ds-trio{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.6rem;margin-top:.6rem;}
.ds-status{display:flex;flex-wrap:wrap;gap:.5rem;margin:.1rem 0 .7rem;}
.ds-status span{background:#fff;border:1px solid var(--line);border-radius:999px;padding:.3rem .8rem;font-size:.84rem;color:var(--text);}
.ds-quad{grid-template-columns:repeat(4,minmax(0,1fr));}
.ds-pos{font-weight:500;color:var(--muted);font-size:.76rem;margin-right:.2rem;}
.ds-chunk-head code{font-size:.74rem;background:#fff;border:1px solid var(--line);border-radius:6px;padding:.05rem .35rem;color:var(--navy);}
.ds-check{display:flex;flex-wrap:wrap;align-items:center;gap:.4rem;margin:.2rem 0 .6rem;font-size:.86rem;color:var(--navy);}
.ds-conclusion{background:#fff;border:1px solid var(--line);border-left:4px solid var(--blue);border-radius:16px;padding:1rem 1.2rem;box-shadow:var(--shadow-sm);}
.ds-conclusion p{margin:.25rem 0;font-size:.93rem;color:var(--text);} .ds-conclusion .small{font-size:.82rem;color:var(--muted);}
.footer{color:#94A3B8;text-align:center;font-size:.74rem;padding-top:1rem;}
@media (max-width: 760px){
  .st-key-hero{padding:1.1rem;} .hero-img img{height:130px;} .hero-title{white-space:normal;}
}
</style>
""", unsafe_allow_html=True)




# =========================================================
# AUTHENTIFICATION - SIGN IN / SIGN UP
# =========================================================
from src.database.auth import login_user, register_user, logout_user
from src.database.session import init_session, save_session, clear_session, get_supabase, current_role

init_session()

if "auth_page" not in st.session_state:
    st.session_state.auth_page = "login"

if not st.session_state.is_authenticated:
    owl_path = ASSETS_DIR / "studentai_owl_mascot.png"
    if not owl_path.exists():
        owl_path = HERO_PATH if HERO_PATH.exists() else LOGO_PATH

    owl_base64 = ""
    if owl_path.exists():
        owl_base64 = base64.b64encode(owl_path.read_bytes()).decode("utf-8")

    st.markdown(f"""
    <style>
    .stApp {{
        background:
            radial-gradient(900px 500px at 85% 15%, #E2ECFF 0%, rgba(226,236,255,0) 65%),
            linear-gradient(135deg, #F4F8FF 0%, #EAF2FF 100%);
    }}
    [data-testid="stMainBlockContainer"] {{
        max-width: 1040px !important;
        padding-top: 1.1rem !important;
        padding-bottom: 1rem !important;
        position: relative;
        z-index: 2;
    }}
    .login-brand {{
        text-align: center;
        font-family: 'Poppins', sans-serif;
        font-size: 2.65rem;
        font-weight: 800;
        color: #0F2148;
        letter-spacing: -1.5px;
        margin: 0 0 1rem;
    }}
    .login-brand span {{ color: #2563EB; }}
    .st-key-login_card, .st-key-signup_card {{
        width: 100%;
        max-width: 570px;
        margin: 0 auto !important;
        padding: 1.5rem 2rem 1.15rem;
        box-sizing: border-box;
        background: rgba(255,255,255,.96);
        border: 1px solid #E1EAF8;
        border-radius: 25px;
        box-shadow: 0 14px 38px rgba(37,99,235,.13);
        position: relative;
        z-index: 3;
        backdrop-filter: blur(8px);
    }}
    .login-icon {{
        width: 60px; height: 60px; border-radius: 50%;
        background: #E3ECFD; color: #2563EB;
        display: flex; align-items: center; justify-content: center;
        font-size: 2rem; margin: 0 auto .45rem;
    }}
    .login-title {{
        color: #0F2148; font-family: 'Poppins', sans-serif;
        font-size: 2.05rem; font-weight: 750;
        text-align: center; margin: 0;
    }}
    .login-subtitle {{
        text-align: center; color: #64748B;
        font-size: .96rem; margin: .2rem 0 1.15rem;
    }}
    .st-key-login_card [data-testid="stForm"],
    .st-key-signup_card [data-testid="stForm"] {{
        border: 0 !important; padding: 0 !important;
        background: transparent !important;
    }}
    .st-key-login_card [data-testid="stTextInput"] input,
    .st-key-signup_card [data-testid="stTextInput"] input {{
        background: #F1F6FF !important;
        border: 1px solid #C9DCFF !important;
        border-radius: 11px !important;
        min-height: 44px; color: #0F2148 !important;
    }}
    .st-key-login_card [data-testid="stWidgetLabel"] p,
    .st-key-signup_card [data-testid="stWidgetLabel"] p {{
        color: #0F2148 !important; font-weight: 600;
    }}
    .st-key-login_card .stFormSubmitButton button,
    .st-key-signup_card .stFormSubmitButton button {{
        width: 100%; min-height: 47px; border: 0 !important;
        border-radius: 11px !important;
        background: linear-gradient(100deg, #2563EB, #347CF5) !important;
        color: #FFFFFF !important; font-size: 1rem; font-weight: 700;
        box-shadow: 0 7px 16px rgba(37,99,235,.20);
    }}
    .st-key-login_card .stFormSubmitButton button:hover,
    .st-key-signup_card .stFormSubmitButton button:hover {{ background: #1D4ED8 !important; }}
    .login-footer {{
        text-align: center; color: #64748B;
        margin-top: .9rem; font-size: .9rem;
    }}
    .owl-background {{
        position: fixed; top: 5%; right: 1.5%;
        width: min(43vw, 500px); height: min(78vh, 500px);
        z-index: 0; pointer-events: none; opacity: .30;
    }}
    .owl-background img {{
        width: 100%; height: 100%; object-fit: contain;
        filter: blur(1.4px);
    }}
    @media (max-width: 700px) {{
        .login-brand {{ font-size: 2.15rem; }}
        .st-key-login_card, .st-key-signup_card {{ padding: 1.2rem 1.1rem .9rem; }}
        .owl-background {{ width: 75vw; height: 45vh; right: -12%; top: 18%; opacity: .16; }}
    }}
    </style>
    """, unsafe_allow_html=True)

    if owl_base64:
        st.markdown(f"""
        <div class="owl-background">
            <img src="data:image/png;base64,{owl_base64}" alt="Mascotte StudentAI">
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="login-brand">Student<span>AI</span></div>', unsafe_allow_html=True)

    _, auth_column, _ = st.columns([1, 1.55, 1], gap="small")
    with auth_column:
        if st.session_state.auth_page == "login":
            with st.container(key="login_card"):
                st.markdown("""
                <div class="login-icon">♙</div>
                <div class="login-title">Sign in</div>
                <div class="login-subtitle">Connecte-toi à ton espace étudiant</div>
                """, unsafe_allow_html=True)

                with st.form("login_form"):
                    email = st.text_input("✉ Adresse e-mail", placeholder="exemple@email.com")
                    password = st.text_input("Mot de passe", placeholder="Ton mot de passe", type="password")
                    login_submitted = st.form_submit_button("Se connecter", width="stretch")

                if login_submitted:
                    if not email or not password:
                        st.warning("Remplis tous les champs.")
                    else:
                        try:
                            response = login_user(email, password)
                            if response.user and response.session:
                                save_session(response)
                                st.rerun()
                            else:
                                st.error("Connexion impossible. Vérifie tes identifiants.")
                        except Exception:
                            st.error("E-mail ou mot de passe incorrect.")

                st.markdown('<div class="login-footer">Pas encore de compte ?</div>', unsafe_allow_html=True)
                if st.button("Créer un compte", key="go_to_signup", width="stretch"):
                    st.session_state.auth_page = "signup"
                    st.rerun()

        else:
            with st.container(key="signup_card"):
                st.markdown("""
                <div class="login-icon">✦</div>
                <div class="login-title">Sign up</div>
                <div class="login-subtitle">Crée ton espace étudiant StudentAI</div>
                """, unsafe_allow_html=True)

                with st.form("signup_form"):
                    full_name = st.text_input("Nom complet", placeholder="Ton nom et prénom")
                    signup_email = st.text_input("✉ Adresse e-mail", placeholder="exemple@email.com")
                    signup_password = st.text_input("Mot de passe", placeholder="Choisis un mot de passe", type="password")
                    confirm_password = st.text_input("Confirmer le mot de passe", placeholder="Répète ton mot de passe", type="password")
                    signup_submitted = st.form_submit_button("Créer mon compte", width="stretch")

                if signup_submitted:
                    if not full_name.strip() or not signup_email.strip() or not signup_password or not confirm_password:
                        st.warning("Remplis tous les champs.")
                    elif signup_password != confirm_password:
                        st.warning("Les deux mots de passe ne correspondent pas.")
                    elif len(signup_password) < 6:
                        st.warning("Le mot de passe doit contenir au moins 6 caractères.")
                    else:
                        try:
                            response = register_user(signup_email.strip(), signup_password, full_name.strip())
                            if response.user and response.session:
                                save_session(response)
                                st.success("Compte créé avec succès !")
                                st.rerun()
                            elif response.user:
                                st.success("Compte créé ! Vérifie ta boîte e-mail pour confirmer ton adresse avant de te connecter.")
                            else:
                                st.error("La création du compte n'a pas abouti. Réessaie.")
                        except Exception:
                            st.error("Impossible de créer le compte. Vérifie l'adresse e-mail ou réessaie plus tard.")

                st.markdown('<div class="login-footer">Tu as déjà un compte ?</div>', unsafe_allow_html=True)
                if st.button("Se connecter", key="back_to_login", width="stretch"):
                    st.session_state.auth_page = "login"
                    st.rerun()

    st.stop()


# Nom du compte connecté (métadonnées Supabase)
current_user = st.session_state.get("user")
user_metadata = getattr(current_user, "user_metadata", None) or {}
USER_NAME = (user_metadata.get("full_name") or "").strip()
if not USER_NAME:
    user_email = getattr(current_user, "email", "") or ""
    USER_NAME = user_email.split("@")[0] if user_email else "Étudiant"
USER_ROLE = "Étudiante"


# =========================================================
# Session state
# =========================================================
defaults = {
    "current_page": "Accueil",
    "course_name": None,
    "course_text": None,
    "chunks": [],
    "messages": [],
    "assistant_mode": "Question",
    # Ajouts design (n'affectent pas la logique RAG)
    "courses": [],          # cours chargés dans la session : name, text, chunks, loaded
    "library": [],          # résumés et quiz générés
    "activity": [],         # journal d'activité
    "pending_action": None, # "Résumé" ou "Quiz" à lancer dans la discussion
    "conversations": [],
    "active_conversation_id": None,
    "chunk_embeddings": [],
    # Ressources Supabase
    "course_key": None,             # identifiant du cours actif (course_id Supabase)
    "course_id": None,
    "document_id": None,
    "resources_loaded_for": None,   # id de l'utilisateur dont les ressources sont chargées
    "load_error": None,
    "conversations_loaded_for": None,  # id de l'utilisateur dont les conversations MongoDB sont chargées
    "confirm_delete": None,            # ressource de la Bibliothèque en attente de confirmation
    # Quiz : passage et résultats
    "attempts": [],        # tentatives enregistrées dans Supabase (attempts)
    "taking_quiz": None,   # (clé du quiz, page où il est passé)
    "quiz_result": None,   # résultat de la dernière tentative affichée
    "quiz_nonce": 0,       # change à chaque nouvelle tentative (réinitialise les réponses)
    "quiz_step": 0,        # question affichée (une à la fois)
    "quiz_picks": {},      # réponses choisies : {numéro de question: "A".."D"}
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =========================================================
# Petits helpers (design)
# =========================================================
ICONS = {
    "file": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
    "quiz": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="m8 12 2.5 2.5L16 9"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "book": '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5M19 17H6"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "trophy": '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>',
    "chev": '<path d="m9 6 6 6-6 6"/>',
    "play": '<path d="M8 5v14l11-7z" fill="currentColor"/>',
    "logout": '<path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3M10 17l-5-5 5-5M5 12h11"/>',
}


def icon(name, size=20, color="currentColor"):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def esc(text) -> str:
    return html.escape(str(text))


def ago(ts: datetime) -> str:
    d = datetime.now() - ts
    if d < timedelta(minutes=1):
        return "à l’instant"
    if d < timedelta(hours=1):
        return f"il y a {d.seconds // 60} min"
    if d < timedelta(days=1):
        return f"il y a {d.seconds // 3600} h"
    return "hier" if d.days == 1 else f"il y a {d.days} jours"


def image_as_html(path: Path, width: int = 150) -> str:
    if not path.exists():
        return '<div style="font-size:5.5rem">🦉</div>'
    encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
    return f'<img src="data:image/png;base64,{encoded}" style="width:{width}px;height:auto;object-fit:contain" alt="Mascotte StudentAI">'


def hero_image_html() -> str:
    path = HERO_PATH if HERO_PATH.exists() else LOGO_PATH
    if not path.exists():
        return '<div class="hero-img" style="font-size:7rem">🦉</div>'
    encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
    leaves = ('<svg class="leaves" viewBox="0 0 340 120" aria-hidden="true">'
              '<ellipse cx="170" cy="118" rx="165" ry="26" fill="#C9DBFB" opacity=".7"/>'
              '<path d="M40 112 C 20 60, 50 25, 85 15 C 92 60, 75 95, 40 112 Z" fill="#A9C6F6" opacity=".75"/>'
              '<path d="M75 115 C 85 75, 120 55, 150 58 C 140 92, 110 112, 75 115 Z" fill="#BCD3F9" opacity=".8"/>'
              '<path d="M300 112 C 322 65, 295 28, 262 18 C 252 60, 268 95, 300 112 Z" fill="#A9C6F6" opacity=".75"/>'
              '<path d="M268 116 C 258 80, 228 62, 200 64 C 208 96, 236 112, 268 116 Z" fill="#BCD3F9" opacity=".8"/></svg>')
    return (f'<div class="hero-img">{leaves}<img src="data:image/png;base64,{encoded}" '
            f'alt="Hibou StudentAI qui lit un livre"></div>')


def show_hero(title: str, subtitle: str, description: str = ""):
    """En-tête compact des pages secondaires."""
    st.markdown(
        f"""<div class="page-head"><div><h2>{title}</h2><p>{subtitle}{(' · ' + description) if description else ''}</p></div>
        {image_as_html(LOGO_PATH, 72)}</div>""",
        unsafe_allow_html=True,
    )


def section(title):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def log(icon_name, tone, title, sub):
    st.session_state.activity.insert(0, {"icon": icon_name, "tone": tone, "title": title, "sub": sub, "ts": datetime.now()})
    del st.session_state.activity[30:]


def go(page, action=None):
    """Callback de navigation : sûr à utiliser dans on_click."""
    st.session_state.current_page = page
    if action:
        st.session_state.pending_action = action


def find_course(key):
    for c in st.session_state.courses:
        if c.get("key") == key:
            return c
    return None


def activate_course(key, load_messages=True):
    """Rend un cours actif et recharge son contenu (chunks + embeddings) si besoin."""
    c = find_course(key)
    if not c:
        return False
    if not _has_items(c.get("chunks")) or not _has_items(c.get("chunk_embeddings")):
        with st.spinner(f"Chargement du cours « {c['name']} »…"):
            ensure_course_content(c)
    st.session_state.course_key = c["key"]
    st.session_state.course_name = c["name"]
    st.session_state.course_text = c["text"]
    st.session_state.chunks = c["chunks"]
    st.session_state.chunk_embeddings = c["chunk_embeddings"]
    st.session_state.course_id = c.get("course_id")
    st.session_state.document_id = c.get("document_id")
    if load_messages:
        st.session_state.messages = c.setdefault("messages", [])
    return True


def clear_active_course():
    """Aucun cours sélectionné (nouvelle discussion vide)."""
    for k in ("course_key", "course_id", "document_id", "course_name", "course_text"):
        st.session_state[k] = None
    st.session_state.chunks = []
    st.session_state.chunk_embeddings = []


def safe_activate(key, load_messages=True):
    try:
        return activate_course(key, load_messages=load_messages)
    except Exception as error:
        st.session_state.load_error = f"Impossible de charger ce cours : {error}"
        return False


def _link_course_to_conversation():
    for conversation in st.session_state.conversations:
        if conversation["id"] == st.session_state.active_conversation_id:
            conversation["course"] = st.session_state.course_name
            conversation["course_key"] = st.session_state.course_key
            if conversation.get("in_db"):
                mongo_update_course(conversation)
            break


def open_course(key):
    # Ouvrir un cours ne doit pas remplacer les messages de la discussion active.
    if safe_activate(key, load_messages=False):
        _link_course_to_conversation()
    go("Assistant IA")


def on_pick_course(widget_key):
    # Changer le cours sans effacer la discussion
    if safe_activate(st.session_state[widget_key], load_messages=False):
        _link_course_to_conversation()


def save_current_conversation():
    """Synchronise la discussion active et enregistre ses nouveaux messages dans MongoDB."""
    conversation_id = st.session_state.active_conversation_id

    if not conversation_id:
        return

    for conversation in st.session_state.conversations:
        if conversation["id"] == conversation_id:

            conversation["messages"] = list(st.session_state.messages)
            conversation["course"] = st.session_state.course_name
            conversation["course_key"] = st.session_state.course_key
            conversation["updated_at"] = datetime.now()

            # Titre automatique : première question, sinon nom du cours
            if conversation["title"] == "Nouvelle discussion":
                for message in conversation["messages"]:
                    if message["role"] == "user":
                        title = message["content"].strip().replace("\n", " ")
                        conversation["title"] = title[:35] or "Nouvelle discussion"
                        break
                else:
                    if conversation["messages"] and conversation["course"]:
                        conversation["title"] = f"Cours · {conversation['course']}"[:35]

            # Enregistrer seulement les messages pas encore envoyés à MongoDB
            saved = conversation.get("saved_count") or 0
            new_messages = conversation["messages"][saved:]
            if new_messages and mongo_save_messages(conversation, new_messages):
                conversation["saved_count"] = len(conversation["messages"])
                conversation["in_db"] = True

            break


def start_new_chat():
    save_current_conversation()

    conversation_id = f"conv_{uuid.uuid4().hex}"

    # Une nouvelle discussion commence vide : aucun cours sélectionné.
    clear_active_course()

    conversation = {
        "id": conversation_id,
        "title": "Nouvelle discussion",
        "course": None,
        "course_key": None,
        "messages": [],
        "saved_count": 0,      # nombre de messages déjà enregistrés dans MongoDB
        "in_db": False,        # la conversation est créée dans MongoDB au premier message
        "created_at": datetime.now(),
        "updated_at": datetime.now(),
    }

    st.session_state.conversations.insert(0, conversation)
    st.session_state.active_conversation_id = conversation_id
    st.session_state.messages = []
    st.session_state.pending_action = None


def open_conversation(conversation_id):
    save_current_conversation()

    for conversation in st.session_state.conversations:
        if conversation["id"] == conversation_id:

            # Ancienne conversation : ses messages sont chargés depuis MongoDB à l'ouverture
            if conversation.get("messages") is None:
                try:
                    conversation["messages"] = mongo_load_messages(conversation_id)
                    conversation["saved_count"] = len(conversation["messages"])
                except Exception as error:
                    st.session_state.load_error = f"Impossible d'ouvrir cette discussion : {error}"
                    return

            course_key = conversation.get("course_key")

            if course_key and find_course(course_key):
                if course_key != st.session_state.course_key:
                    safe_activate(course_key, load_messages=False)
            else:
                clear_active_course()

            st.session_state.active_conversation_id = conversation_id
            st.session_state.messages = list(conversation.get("messages") or [])
            st.session_state.pending_action = None
            break


def ensure_conversation():
    if not st.session_state.active_conversation_id:
        start_new_chat()


# Créer une première discussion au démarrage si nécessaire.
ensure_conversation()


def weekly_count():
    """Activités de la semaine : questions, résumés et quiz générés (session) + quiz passés (base)."""
    week_ago = datetime.now() - timedelta(days=7)
    session = sum(1 for a in st.session_state.activity if a["ts"] >= week_ago and a["icon"] != "file")
    passed = sum(1 for a in st.session_state.attempts if a["ts"] >= week_ago)
    return session + passed


def counts():
    acts = st.session_state.activity
    return (
        len(st.session_state.courses),
        sum(1 for a in acts if a["title"] == "Question posée"),
        len(st.session_state.attempts),
    )


# =========================================================
# Fonctions RAG d'origine (inchangées)
# =========================================================

@st.cache_data(show_spinner=False, max_entries=64)
def _encode_chunks_cached(chunks):
    """Calcule les embeddings une seule fois pour un contenu identique.

    Le cache est conservé entre les reruns Streamlit et partagé entre les
    sessions du même serveur. Après un redémarrage complet du serveur, le
    premier calcul sera nécessaire à nouveau.
    """
    from src.rag.embedding_search import encode_chunks
    return encode_chunks(list(chunks))


def clean_text_for_db(text) -> str:
    """Retire les caractères que PostgreSQL ne peut pas stocker dans une colonne text.

    - \x00 (caractère nul), parfois produit par l'extraction PDF / OCR → erreur 22P05 ;
    - les « surrogates » Unicode isolés, qui ne sont pas de l'UTF-8 valide.
    """
    text = str(text or "").replace("\x00", "")
    return text.encode("utf-8", "ignore").decode("utf-8", "ignore")


def add_uploaded_pdf(uploaded_file):
    from src.pdf_processing.pdf_processor import process_pdf
    from src.rag.chunker import split_into_chunks
    with st.spinner("Lecture du PDF (extraction du texte / OCR)…"):
        extracted_text = clean_text_for_db(process_pdf(uploaded_file))

    if not extracted_text.strip():
        raise ValueError("Aucun texte n'a pu être extrait de ce PDF.")

    st.session_state.course_name = Path(uploaded_file.name).stem.replace("_", " ").replace("-", " ").title()
    st.session_state.course_text = extracted_text
    st.session_state.chunks = [c for c in (clean_text_for_db(c) for c in split_into_chunks(extracted_text)) if c.strip()]

    # Calculer les embeddings une seule fois
    with st.spinner("Préparation de la recherche intelligente…"):
        st.session_state.chunk_embeddings = _encode_chunks_cached(
            tuple(st.session_state.chunks)
        )

    st.session_state.messages = []

    return len(st.session_state.chunks)



def answer_question(question: str) -> str:
    from src.rag.retriever import retrieve_relevant_chunks
    from src.rag.prompt_builder import build_prompt
    from src.rag.llm_client import generate_response

    retrieved = retrieve_relevant_chunks(
        question,
        st.session_state.chunks,
        top_k=3,
        chunk_embeddings=st.session_state.chunk_embeddings
    )

    if not retrieved:
        return "Je n'ai pas trouvé d'information pertinente dans le cours pour répondre à cette question."

    prompt = build_prompt(question, retrieved)
    return generate_response(prompt)

def generate_course_content(mode: str) -> str:
    from src.rag.llm_client import generate_response

    course_text = st.session_state.course_text
    if mode == "Résumé":
        prompt = f"""
Tu es un assistant pédagogique. Fais un résumé clair et structuré du cours ci-dessous.
Utilise des titres courts et des listes à puces. N'ajoute aucune information absente du cours.

COURS :
{course_text[:24000]}
"""
    else:
        prompt = f"""
Tu es un assistant pédagogique. Crée un quiz de 5 questions à choix multiples à partir du cours ci-dessous.
Pour chaque question, propose 4 choix (A, B, C, D), puis indique la bonne réponse et une brève explication.
Utilise uniquement les informations du cours.

Respecte exactement ce format pour chaque question :
### Question 1
Texte de la question
A) premier choix
B) deuxième choix
C) troisième choix
D) quatrième choix
Bonne réponse : B
Explication : une phrase courte.

COURS :
{course_text[:24000]}
"""
    return generate_response(prompt)


def persist_course_to_supabase(uploaded_file):
    """Enregistre le PDF, son cours et ses chunks dans Supabase."""
    supabase = _db()   # client authentifié de l'étudiant (rôle authenticated)

    user = st.session_state.get("user")
    if not user or not getattr(user, "id", None):
        raise RuntimeError(
            "Utilisateur Supabase non identifié. Reconnecte-toi puis réessaie."
        )

    student_id = str(user.id)
    course_id = str(uuid.uuid4())
    document_id = str(uuid.uuid4())

    # Nom original pour la base de données.
    safe_name = Path(uploaded_file.name).name

    # Nom simplifié pour éviter les problèmes de caractères dans Storage.
    storage_name = unicodedata.normalize("NFKD", safe_name)
    storage_name = storage_name.encode("ascii", "ignore").decode("ascii")
    storage_name = re.sub(r"[^a-zA-Z0-9._-]", "_", storage_name)

    if not storage_name:
        storage_name = "cours.pdf"

    storage_path = f"{student_id}/{course_id}/{storage_name}"

    uploaded_to_storage = False
    created_course = False
    created_document = False
    stage = "initialisation"

    try:
        # ÉTAPE 1 : création du cours
        stage = "insertion courses"

        supabase.table("courses").insert({
            "id": course_id,
            "student_id": student_id,
            "title": st.session_state.course_name,
            "description": f"Cours importé depuis {safe_name}",
        }).execute()

        created_course = True

        # ÉTAPE 2 : upload du PDF
        stage = "upload Storage"

        supabase.storage.from_("course-pdfs").upload(
            path=storage_path,
            file=uploaded_file.getvalue(),
            file_options={
                "content-type": "application/pdf",
                "upsert": "false",
            },
        )

        uploaded_to_storage = True

        # ÉTAPE 3 : enregistrement des informations du document
        stage = "insertion documents"

        supabase.table("documents").insert({
            "id": document_id,
            "course_id": course_id,
            "file_name": safe_name,
            "storage_path": storage_path,
        }).execute()

        created_document = True

        # Préparation des chunks
        chunk_rows = [
            {
                "document_id": document_id,
                "content": clean_text_for_db(chunk),
                "chunk_index": index,
            }
            for index, chunk in enumerate(st.session_state.chunks)
        ]

        # ÉTAPE 4 : enregistrement des chunks
        stage = "insertion chunks"

        if chunk_rows:
            supabase.table("chunks").insert(chunk_rows).execute()

        return {
            "course_id": course_id,
            "document_id": document_id,
            "storage_path": storage_path,
            "saved": True,
        }

    except Exception as error:
        # Nettoyage en cas d'échec.
        try:
            if uploaded_to_storage:
                supabase.storage.from_("course-pdfs").remove([storage_path])
        except Exception:
            pass

        try:
            if created_document:
                supabase.table("documents").delete().eq(
                    "id", document_id
                ).execute()
        except Exception:
            pass

        try:
            if created_course:
                supabase.table("courses").delete().eq(
                    "id", course_id
                ).execute()
        except Exception:
            pass

        raise RuntimeError(
            f"Échec à l'étape : {stage}. "
            "Le PDF a été traité, mais son enregistrement Supabase a échoué. "
            f"Détail : {_db_error(error)}"
        ) from error


def register_loaded_course(file_name, n_chunks, uploaded_file):
    """Enregistre le cours dans Supabase puis le garde en session comme cours actif."""
    persistence = persist_course_to_supabase(uploaded_file)
    key = persistence["course_id"]
    st.session_state.courses = [c for c in st.session_state.courses if c.get("key") != key]
    st.session_state.courses.insert(0, {
        "key": key,
        "name": st.session_state.course_name, "file": file_name,
        "text": st.session_state.course_text, "chunks": st.session_state.chunks,
        "messages": [], "n_chunks": n_chunks, "loaded": datetime.now(),
        "chunk_embeddings": st.session_state.chunk_embeddings,
        "document_ids": [persistence["document_id"]],
        **persistence,
    })
    st.session_state.course_key = key
    st.session_state.course_id = persistence["course_id"]
    st.session_state.document_id = persistence["document_id"]
    log("file", "purple", "Cours importé", st.session_state.course_name)
    return persistence


# =========================================================
# Supabase — relecture des ressources de l'utilisateur
# =========================================================
# Noms des colonnes de summaries / quizzes / questions.
# Adapte-les ici si ta base utilise d'autres noms (voir la requête SQL de vérification).
DB_SCHEMA = {
    "summaries": {"document": "document_id", "content": "content"},
    "quizzes": {"course": "course_id", "title": "title"},          # "title": None si la colonne n'existe pas
    "questions": {
        "quiz": "quiz_id",
        "text": "question_text",
        "options": "options",            # jsonb (liste des 4 choix)
        "answer": "correct_answer",      # lettre A, B, C ou D
        "explanation": "explanation",    # None si la colonne n'existe pas
        "position": None,                # colonne d'ordre (ex. "position"), si ta table en a une
    },
}
DB_SCHEMA.update({
    # Tentatives de quiz et réponses (adapte les noms si ta base est différente)
    "attempts": {"student": "student_id", "quiz": "quiz_id", "score": "score",
                 "completed": "completed_at",   # date de fin de la tentative (None si la colonne n'existe pas)
                 "total": None},                # ex. "total_questions" si la colonne existe
    "answers": {"attempt": "attempt_id", "question": "question_id",
                "selected": "selected_answer", "correct": "is_correct"},
})
SCORE_IS_PERCENT = True          # score enregistré en % (0–100) ; False = nombre de bonnes réponses
QUESTION_OPTIONS_AS_JSON = True  # False si "options" est une colonne text : les choix sont alors séparés par des retours à la ligne
PAGE_SIZE = 1000                 # limite par requête de l'API Supabase
ID_BATCH = 100                   # nombre d'identifiants par filtre « in »


def _db():
    """Client Supabase de l'étudiant connecté : chaque requête part avec son JWT (rôle authenticated)."""
    return get_supabase()


def _db_error(error):
    """Message d'erreur Supabase lisible, avec le rôle utilisé pour la requête."""
    text = str(error)
    hint = ""
    if "permission denied for table" in text:
        hint = (" — la table n’autorise pas ce rôle (droits GRANT). Si le rôle est authenticated, "
                "donne-lui les droits sur la table ; ne les donne jamais à anon.")
    elif "row-level security" in text:
        hint = " — refusé par une politique RLS (vérifie student_id / la propriété du cours)."
    return f"{text} (rôle : {current_role()}){hint}"


def _student_id():
    user = st.session_state.get("user")
    uid = getattr(user, "id", None)
    if not uid:
        raise RuntimeError("Utilisateur Supabase non identifié. Reconnecte-toi puis réessaie.")
    return str(uid)


def _has_items(value):
    return value is not None and len(value) > 0


def _to_dt(value):
    if isinstance(value, datetime):
        return value.astimezone().replace(tzinfo=None) if value.tzinfo else value
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt.astimezone().replace(tzinfo=None) if dt.tzinfo else dt
    except (TypeError, ValueError):
        return datetime.now()


def _fetch_all(build_query):
    """Lit toutes les lignes d'une requête, page par page (l'API renvoie 1000 lignes max)."""
    rows, start = [], 0
    while True:
        data = build_query().range(start, start + PAGE_SIZE - 1).execute().data or []
        rows.extend(data)
        if len(data) < PAGE_SIZE:
            return rows
        start += PAGE_SIZE


def _fetch_in(table, column, ids, select="*", order=("id",)):
    """SELECT … WHERE column IN (ids), par lots, avec pagination."""
    ids = [i for i in dict.fromkeys(ids) if i]
    rows = []
    for k in range(0, len(ids), ID_BATCH):
        batch = ids[k:k + ID_BATCH]

        def build(batch=batch):
            query = _db().table(table).select(select).in_(column, batch)
            for col in order:
                query = query.order(col)
            return query

        rows.extend(_fetch_all(build))
    return rows


def ensure_course_content(c):
    """Recharge les chunks d'un cours enregistré et calcule ses embeddings (une seule fois)."""
    if not _has_items(c.get("chunks")):
        if not c.get("document_ids"):
            raise RuntimeError("ce cours n'a aucun document enregistré.")
        rows = _fetch_in("chunks", "document_id", c["document_ids"],
                         select="document_id,chunk_index,content", order=("document_id", "chunk_index"))
        chunks = [r["content"] for r in rows if (r.get("content") or "").strip()]
        if not chunks:
            raise RuntimeError("aucun passage n'est enregistré pour ce cours.")
        c["chunks"] = chunks
        c["text"] = "\n\n".join(chunks)
        c["n_chunks"] = len(chunks)
    if not _has_items(c.get("chunk_embeddings")):
        with st.spinner("Préparation de la recherche intelligente…"):
            c["chunk_embeddings"] = _encode_chunks_cached(tuple(c["chunks"]))
    c.setdefault("messages", [])


def _parse_options(value):
    if value is None:
        return []
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError:
            value = [line for line in value.splitlines() if line.strip()]
    if isinstance(value, dict):
        value = [value[k] for k in sorted(value)]
    return [re.sub(r"^\s*[A-Da-d]\s*[).:]\s*", "", str(v)).strip() for v in value]


def quiz_to_markdown(question_rows):
    Q = DB_SCHEMA["questions"]
    parts = []
    for i, row in enumerate(question_rows, start=1):
        lines = [f"### Question {i}", str(row.get(Q["text"]) or "")]
        for letter, option in zip("ABCD", _parse_options(row.get(Q["options"]))):
            lines.append(f"{letter}) {option}")
        if row.get(Q["answer"]):
            lines.append(f"**Bonne réponse : {row[Q['answer']]}**")
        if Q["explanation"] and row.get(Q["explanation"]):
            lines.append(f"Explication : {row[Q['explanation']]}")
        parts.append("\n\n".join(lines))
    return "\n\n".join(parts) or "_Ce quiz ne contient aucune question._"


def question_from_row(row):
    Q = DB_SCHEMA["questions"]
    return {
        "id": row.get("id"),
        "text": str(row.get(Q["text"]) or ""),
        "options": _parse_options(row.get(Q["options"])),
        "answer": (str(row.get(Q["answer"]) or "").strip().upper()[:1] or None),
        "explanation": (row.get(Q["explanation"]) if Q["explanation"] else "") or "",
    }


def load_library(courses):
    """Résumés (summaries) et quiz (quizzes + questions) de l'utilisateur."""
    S, Q, QQ = DB_SCHEMA["summaries"], DB_SCHEMA["quizzes"], DB_SCHEMA["questions"]
    course_title = {c["course_id"]: c["name"] for c in courses if c.get("course_id")}
    doc_course = {d: c["name"] for c in courses for d in c.get("document_ids", [])}
    items, problems = [], []

    try:
        for r in _fetch_in("summaries", S["document"], list(doc_course)):
            items.append({"type": "Résumé", "course": doc_course.get(r.get(S["document"]), "Cours"),
                          "content": r.get(S["content"]) or "", "ts": _to_dt(r.get("created_at")),
                          "db_id": r.get("id")})
    except Exception as error:
        problems.append(f"résumés ({error})")

    try:
        quiz_rows = _fetch_in("quizzes", Q["course"], list(course_title))
        # Ordre des questions : colonne "position" si elle existe, sinon ordre d'insertion.
        question_rows = _fetch_in("questions", QQ["quiz"], [q["id"] for q in quiz_rows],
                                  order=(QQ["position"],) if QQ["position"] else ())
        by_quiz = {}
        for row in question_rows:
            by_quiz.setdefault(row.get(QQ["quiz"]), []).append(row)
        for q in quiz_rows:
            rows = by_quiz.get(q["id"], [])
            items.append({"type": "Quiz", "course": course_title.get(q.get(Q["course"]), "Cours"),
                          "course_id": q.get(Q["course"]),
                          "content": quiz_to_markdown(rows),
                          "questions": [question_from_row(r) for r in rows],
                          "ts": _to_dt(q.get("created_at")), "db_id": q["id"]})
    except Exception as error:
        problems.append(f"quiz ({error})")

    items.sort(key=lambda x: x["ts"], reverse=True)
    return items, problems


def load_user_resources():
    """Recharge les cours, documents, nombre de passages, résumés et quiz de l'utilisateur connecté."""
    uid = _student_id()
    same_user = st.session_state.resources_loaded_for == uid
    previous = {c.get("key"): c for c in st.session_state.courses} if same_user else {}
    db = _db()

    course_rows = _fetch_all(lambda: db.table("courses").select("*")
                             .eq("student_id", uid).order("created_at", desc=True).order("id"))
    course_ids = [r["id"] for r in course_rows]
    doc_rows = _fetch_in("documents", "course_id", course_ids)
    docs_by_course = {}
    for d in doc_rows:
        docs_by_course.setdefault(d["course_id"], []).append(d)
    chunk_count = {}
    for r in _fetch_in("chunks", "document_id", [d["id"] for d in doc_rows], select="id,document_id"):
        chunk_count[r["document_id"]] = chunk_count.get(r["document_id"], 0) + 1

    courses = []
    for r in course_rows:
        docs = docs_by_course.get(r["id"], [])
        first_doc = docs[0] if docs else {}
        old = previous.get(r["id"], {})
        courses.append({
            "key": r["id"], "course_id": r["id"], "saved": True,
            "name": r.get("title") or "Cours sans titre",
            "document_id": first_doc.get("id"),
            "document_ids": [d["id"] for d in docs],
            "file": first_doc.get("file_name", ""),
            "storage_path": first_doc.get("storage_path"),
            "loaded": _to_dt(r.get("created_at")),
            "n_chunks": sum(chunk_count.get(d["id"], 0) for d in docs),
            # contenu déjà chargé pendant cette session : on le garde
            "text": old.get("text"), "chunks": old.get("chunks"),
            "chunk_embeddings": old.get("chunk_embeddings"),
            "messages": old.get("messages", []),
        })
    st.session_state.courses = courses

    library, problems = load_library(courses)
    unsaved = [x for x in st.session_state.library if not x.get("db_id")] if same_user else []
    st.session_state.library = sorted(unsaved + library, key=lambda x: x["ts"], reverse=True)

    try:
        st.session_state.attempts = load_attempts()
    except Exception as error:
        st.session_state.attempts = []
        problems.append(f"résultats des quiz ({error})")

    # Le cours actif n'existe plus (autre utilisateur, suppression) : on le désactive.
    if st.session_state.course_key and not find_course(st.session_state.course_key):
        for k in ("course_key", "course_id", "document_id", "course_name", "course_text"):
            st.session_state[k] = None
        st.session_state.chunks, st.session_state.chunk_embeddings = [], []

    st.session_state.resources_loaded_for = uid
    if problems:
        st.session_state.load_error = ("Tes cours sont chargés, mais une partie de la Bibliothèque n’a pas pu être lue : "
                                       + " ; ".join(problems))


def refresh_resources():
    st.session_state.resources_loaded_for = None
    st.session_state.conversations_loaded_for = None
    st.session_state.load_error = None


# =========================================================
# Supabase — enregistrement des résumés et des quiz
# =========================================================
_Q_HEAD = re.compile(r"^\s*(?:#{1,6}\s*)?(?:\*\*)?\s*(?:question|q)\s*(\d+)\s*(?:\*\*)?\s*[:.)\-–]?\s*(?:\*\*)?",
                     re.I | re.M)
_OPT = re.compile(r"^\s*(?:[-*]\s*)?(?:\*\*)?\(?([A-Da-d])\s*[).:\-]\s*(?:\*\*)?\s*(.+?)\s*$")
_ANS_LINE = re.compile(r"^\W*(?:bonne\s+réponse|réponse\s+correcte|réponse|answer)", re.I)
_ANS = re.compile(r"(?:bonne\s+réponse|réponse\s+correcte|réponse|answer)\W*(?:est\s*)?\W*\(?([A-Da-d])\b", re.I)
_EXP = re.compile(r"explication\s*(?:\*\*)?\s*[:：]\s*(?:\*\*)?\s*(.+)", re.I)


def parse_quiz(markdown_text):
    """Découpe le quiz généré en questions : texte, 4 choix, bonne réponse, explication."""
    heads = list(_Q_HEAD.finditer(markdown_text or ""))
    questions = []
    for i, head in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(markdown_text)
        block = markdown_text[head.end():end]
        q_lines, options, answer, explanation = [], {}, None, ""
        for raw in block.splitlines():
            line = raw.strip()
            if not line:
                continue
            exp = _EXP.search(line)
            if _ANS_LINE.match(line):
                found = _ANS.search(line)
                answer = found.group(1).upper() if found else answer
                if exp:
                    explanation = exp.group(1)
                continue
            if exp:
                explanation = exp.group(1)
                continue
            opt = _OPT.match(line)
            if opt and opt.group(1).upper() not in options:
                options[opt.group(1).upper()] = opt.group(2)
                continue
            if not options:
                q_lines.append(line)
        clean = lambda t: re.sub(r"\*\*|__", "", t).strip(" *:#-–")
        text = clean(" ".join(q_lines))
        opts = [clean(options[k]) for k in "ABCD" if k in options]
        if text and len(opts) >= 2:
            questions.append({"text": text, "options": opts, "answer": answer, "explanation": clean(explanation)})
    return questions


def save_summary(content, document_id=None):
    document_id = document_id or st.session_state.document_id
    if not document_id:
        raise RuntimeError("ce cours n'a pas de document enregistré dans Supabase.")
    S = DB_SCHEMA["summaries"]
    summary_id = str(uuid.uuid4())
    _db().table("summaries").insert({"id": summary_id, S["document"]: document_id, S["content"]: content}).execute()
    return summary_id


def save_quiz(content, course_id=None, course_name=None):
    course_id = course_id or st.session_state.course_id
    course_name = course_name or st.session_state.course_name
    if not course_id:
        raise RuntimeError("ce cours n'est pas enregistré dans Supabase.")
    questions = parse_quiz(content)
    if not questions:
        raise RuntimeError("le format du quiz n'a pas été reconnu, il n'a pas été enregistré.")
    Q, QQ = DB_SCHEMA["quizzes"], DB_SCHEMA["questions"]
    quiz_id = str(uuid.uuid4())
    quiz_row = {"id": quiz_id, Q["course"]: course_id}
    if Q["title"]:
        quiz_row[Q["title"]] = f"Quiz · {course_name}"[:200]
    db = _db()
    db.table("quizzes").insert(quiz_row).execute()
    rows = []
    for position, q in enumerate(questions, start=1):
        q["id"] = str(uuid.uuid4())   # id connu tout de suite : utile pour enregistrer les réponses
        row = {
            "id": q["id"],
            QQ["quiz"]: quiz_id,
            QQ["text"]: q["text"],
            QQ["options"]: q["options"] if QUESTION_OPTIONS_AS_JSON else "\n".join(q["options"]),
            QQ["answer"]: q["answer"],
        }
        if QQ["explanation"]:
            row[QQ["explanation"]] = q["explanation"] or None
        if QQ["position"]:
            row[QQ["position"]] = position
        rows.append(row)
    try:
        db.table("questions").insert(rows).execute()
    except Exception:
        try:
            db.table("quizzes").delete().eq("id", quiz_id).execute()
        except Exception:
            pass
        raise
    return quiz_id, questions


# =========================================================
# Bibliothèque — suppression d'un résumé ou d'un quiz
# =========================================================
def library_key(item):
    """Identifiant stable d'une ressource (id Supabase, sinon id de session)."""
    return item.get("db_id") or item.setdefault("uid", f"local_{uuid.uuid4().hex}")


def ask_delete(token):
    """token = "lib:…", "course:…" ou "conv:…" : ce qui attend une confirmation."""
    st.session_state.confirm_delete = token


def cancel_delete():
    st.session_state.confirm_delete = None


def confirm_box(token, box_id, message, on_yes, args):
    """Encadré de confirmation affiché sous l'élément à supprimer."""
    if st.session_state.confirm_delete != token:
        return
    with st.container(key=f"confirm_box_{box_id}"):
        st.markdown(message)
        if box_id.startswith("conv"):
            # Panneau étroit : boutons l'un sous l'autre, en pleine largeur
            yes_col = no_col = st.container()
        else:
            yes_col, no_col, _ = st.columns([1.3, 1, 5])
        yes_col.button("Supprimer", icon=":material/delete:", key=f"confirm_yes_{box_id}",
                       on_click=on_yes, args=args, width="stretch")
        no_col.button("Annuler", key=f"confirm_no_{box_id}", on_click=cancel_delete, width="stretch")


def _delete_in(table, column, ids):
    ids = [i for i in dict.fromkeys(ids) if i]
    for k in range(0, len(ids), ID_BATCH):
        _db().table(table).delete().in_(column, ids[k:k + ID_BATCH]).execute()


def delete_course(key):
    """Supprime un cours et tout ce qui en dépend : quiz, questions, résumés, passages, documents, PDF."""
    st.session_state.confirm_delete = None
    course = find_course(key)
    if course is None:
        return
    deleted_ids = set()
    try:
        course_id = course.get("course_id")
        if course_id:
            db = _db()
            S, Q, QQ = DB_SCHEMA["summaries"], DB_SCHEMA["quizzes"], DB_SCHEMA["questions"]
            docs = _fetch_in("documents", "course_id", [course_id], select="id,storage_path")
            doc_ids = [d["id"] for d in docs]
            quiz_ids = [q["id"] for q in _fetch_in("quizzes", Q["course"], [course_id], select="id")]
            summary_ids = [r["id"] for r in _fetch_in("summaries", S["document"], doc_ids, select="id")]

            # Tentatives de ces quiz (attempts / answers)
            try:
                delete_attempts_of_quizzes(quiz_ids)
            except Exception:
                pass  # colonnes différentes : la suppression des quiz dira si quelque chose bloque

            _delete_in("questions", QQ["quiz"], quiz_ids)
            _delete_in("quizzes", "id", quiz_ids)
            _delete_in("summaries", "id", summary_ids)
            _delete_in("chunks", "document_id", doc_ids)
            paths = [d["storage_path"] for d in docs if d.get("storage_path")]
            if paths:
                try:
                    db.storage.from_("course-pdfs").remove(paths)
                except Exception:
                    pass  # le fichier sera orphelin dans Storage, mais le cours est supprimé
            _delete_in("documents", "id", doc_ids)
            result = db.table("courses").delete().eq("id", course_id).eq("student_id", _student_id()).execute()
            if not result.data:
                raise RuntimeError("Supabase n’a pas supprimé le cours (vérifie les droits RLS).")
            deleted_ids = set(quiz_ids) | set(summary_ids)
    except Exception as error:
        st.session_state.load_error = f"Suppression du cours impossible : {_db_error(error)}"
        return

    st.session_state.courses = [c for c in st.session_state.courses if c.get("key") != key]
    st.session_state.library = [x for x in st.session_state.library if x.get("db_id") not in deleted_ids]
    st.session_state.attempts = [a for a in st.session_state.attempts if a.get("quiz_id") not in deleted_ids]
    if st.session_state.course_key == key:
        clear_active_course()
    for conversation in st.session_state.conversations:
        if conversation.get("course_key") == key:
            conversation["course_key"] = None
    st.toast(f"Cours « {course['name']} » supprimé ✅")


def delete_conversation(conversation_id):
    """Supprime une discussion de MongoDB et de la liste."""
    st.session_state.confirm_delete = None
    conversation = next((c for c in st.session_state.conversations if c["id"] == conversation_id), None)
    if conversation is None:
        return
    try:
        if conversation.get("in_db"):
            collection = mongo_collection()
            if collection is not None:
                collection.delete_one({"conversation_id": conversation_id, "student_id": _student_id()})
    except Exception as error:
        st.session_state.load_error = f"Suppression de la discussion impossible : {error}"
        return
    st.session_state.conversations = [c for c in st.session_state.conversations if c["id"] != conversation_id]
    if st.session_state.active_conversation_id == conversation_id:
        st.session_state.active_conversation_id = None
        st.session_state.messages = []
        start_new_chat()
    st.toast("Discussion supprimée ✅")


def retry_save(key):
    """Réessaie d'enregistrer dans Supabase un résumé ou un quiz resté dans la session."""
    item = next((x for x in st.session_state.library if library_key(x) == key), None)
    if item is None or item.get("db_id"):
        return
    try:
        if item["type"] == "Quiz":
            db_id, questions = save_quiz(item["content"], item.get("course_id"), item.get("course"))
            item["questions"] = questions
        else:
            db_id = save_summary(item["content"], item.get("document_id"))
    except Exception as error:
        st.session_state.load_error = f"Enregistrement toujours impossible : {_db_error(error)}"
        return
    old_key = key
    item["db_id"] = db_id
    item.pop("uid", None)
    # Les messages qui pointaient vers l'ancien identifiant de session suivent le nouveau.
    for m in st.session_state.messages:
        if m.get("quiz_key") == old_key:
            m["quiz_key"] = db_id
    st.toast(f"{item['type']} enregistré dans Supabase ✅")


def confirm_delete(key):
    """Supprime la ressource dans Supabase (résumé, ou quiz + ses questions) puis dans la session."""
    st.session_state.confirm_delete = None
    item = next((x for x in st.session_state.library if library_key(x) == key), None)
    if item is None:
        return
    try:
        if item.get("db_id"):
            db = _db()
            if item["type"] == "Quiz":
                try:
                    delete_attempts_of_quizzes([item["db_id"]])
                except Exception:
                    pass
                db.table("questions").delete().eq(DB_SCHEMA["questions"]["quiz"], item["db_id"]).execute()
                result = db.table("quizzes").delete().eq("id", item["db_id"]).execute()
            else:
                result = db.table("summaries").delete().eq("id", item["db_id"]).execute()
            if not result.data:
                raise RuntimeError("Supabase n’a rien supprimé (vérifie les droits RLS de la table).")
    except Exception as error:
        st.session_state.load_error = f"Suppression impossible : {_db_error(error)}"
        return
    st.session_state.library = [x for x in st.session_state.library if library_key(x) != key]
    if item.get("db_id"):
        st.session_state.attempts = [a for a in st.session_state.attempts if a.get("quiz_id") != item["db_id"]]
    st.toast(f"{item['type']} supprimé ✅")


# =========================================================
# Quiz — tentatives (attempts) et réponses (answers)
# =========================================================
def delete_attempts_of_quizzes(quiz_ids):
    """Supprime les tentatives d'une liste de quiz, et leurs réponses."""
    A, AN = DB_SCHEMA["attempts"], DB_SCHEMA["answers"]
    attempt_ids = [a["id"] for a in _fetch_in("attempts", A["quiz"], quiz_ids, select="id")]
    _delete_in("answers", AN["attempt"], attempt_ids)
    _delete_in("attempts", "id", attempt_ids)


def _quiz_course_names():
    return {x["db_id"]: x["course"] for x in st.session_state.library if x["type"] == "Quiz" and x.get("db_id")}


def load_attempts():
    """Tentatives de l'étudiant connecté, de la plus récente à la plus ancienne."""
    A = DB_SCHEMA["attempts"]
    uid = _student_id()
    db = _db()
    rows = _fetch_all(lambda: db.table("attempts").select("*").eq(A["student"], uid).order("id"))
    names = _quiz_course_names()
    attempts = []
    for r in rows:
        score = float(r.get(A["score"]) or 0)
        total = r.get(A["total"]) if A["total"] else None
        if SCORE_IS_PERCENT:
            pct = score
        else:
            pct = (score / total * 100) if total else 0.0
        attempts.append({
            "id": r["id"], "quiz_id": r.get(A["quiz"]),
            "course": names.get(r.get(A["quiz"]), "Quiz supprimé"),
            "pct": round(pct, 1), "total": total,
            "ts": _to_dt((r.get(A["completed"]) if A["completed"] else None) or r.get("created_at")),
        })
    attempts.sort(key=lambda a: a["ts"], reverse=True)
    return attempts


def save_attempt(item, picks):
    """Calcule le score, enregistre la tentative et ses réponses. Renvoie le résultat."""
    questions = item.get("questions") or []
    details = []
    for q, pick in zip(questions, picks):
        details.append({**q, "pick": pick, "ok": bool(pick and q.get("answer") and pick == q["answer"])})
    correct = sum(d["ok"] for d in details)
    total = len(details)
    pct = round(correct / total * 100, 1) if total else 0.0
    result = {"key": library_key(item), "course": item["course"], "details": details,
              "correct": correct, "total": total, "pct": pct, "saved": False, "error": None}

    if not item.get("db_id"):
        result["error"] = "ce quiz n’est pas enregistré dans Supabase, le score n’est pas sauvegardé."
        return result

    A, AN = DB_SCHEMA["attempts"], DB_SCHEMA["answers"]
    attempt_id = str(uuid.uuid4())
    row = {"id": attempt_id, A["student"]: _student_id(), A["quiz"]: item["db_id"],
           A["score"]: pct if SCORE_IS_PERCENT else correct}
    if A["total"]:
        row[A["total"]] = total
    if A["completed"]:
        row[A["completed"]] = datetime.now(timezone.utc).isoformat()
    db = _db()
    try:
        db.table("attempts").insert(row).execute()
        answer_rows = [{AN["attempt"]: attempt_id, AN["question"]: d.get("id"),
                        AN["selected"]: d["pick"], AN["correct"]: d["ok"]} for d in details if d.get("id")]
        try:
            if answer_rows:
                db.table("answers").insert(answer_rows).execute()
        except Exception:
            db.table("attempts").delete().eq("id", attempt_id).execute()
            raise
    except Exception as error:
        result["error"] = f"le score n’a pas pu être enregistré dans Supabase ({_db_error(error)})."
        return result

    result["saved"] = True
    st.session_state.attempts.insert(0, {"id": attempt_id, "quiz_id": item["db_id"], "course": item["course"],
                                         "pct": pct, "total": total, "ts": datetime.now()})
    return result


def _reset_quiz_answers():
    st.session_state.quiz_nonce += 1
    st.session_state.quiz_step = 0
    st.session_state.quiz_picks = {}


def start_quiz(key, page):
    st.session_state.taking_quiz = (key, page)
    st.session_state.quiz_result = None
    _reset_quiz_answers()
    st.session_state.current_page = page


def leave_quiz():
    st.session_state.taking_quiz = None
    st.session_state.quiz_result = None


def retry_quiz():
    st.session_state.quiz_result = None
    _reset_quiz_answers()


def _store_pick(i, widget_key):
    st.session_state.quiz_picks[i] = st.session_state.get(widget_key)


def _quiz_move(step):
    st.session_state.quiz_step = max(0, st.session_state.quiz_step + step)


def _quiz_goto(i):
    st.session_state.quiz_step = i


def score_label(pct):
    if pct >= 80:
        return "Excellent travail ! 🏆", "green"
    if pct >= 50:
        return "Bien joué, continue comme ça ! 💪", "orange"
    return "À revoir : relis ton cours et réessaie 📚", "red"


def render_quiz_player(page):
    """Affiche le quiz en cours (ou son résultat) si l'étudiant en passe un sur cette page. Renvoie True si affiché."""
    taking = st.session_state.taking_quiz
    if not taking or taking[1] != page:
        return False
    key = taking[0]
    item = next((x for x in st.session_state.library if library_key(x) == key), None)
    if item is None or not item.get("questions"):
        st.session_state.taking_quiz = None
        st.warning("Ce quiz n’est plus disponible ou ne contient pas de questions lisibles.")
        return False

    questions = item["questions"]
    result = st.session_state.quiz_result

    with st.container(key="panel_quiz"):
        head, close = st.columns([6, 1.3], vertical_alignment="center")
        head.markdown(
            f'<div class="quiz-head"><span class="quiz-tag">🧠 Quiz</span>'
            f'<div><div class="quiz-title">{esc(item["course"])}</div>'
            f'<div class="quiz-sub">{len(questions)} questions · choisis une réponse par question</div></div></div>',
            unsafe_allow_html=True)
        close.button("Quitter", icon=":material/close:", key="quiz_leave", on_click=leave_quiz,
                     width="stretch")

        # ---------- Résultat ----------
        if result and result["key"] == key:
            message, tone = score_label(result["pct"])
            st.markdown(
                f"""<div class="quiz-score tone-{tone}">
                  <div class="big">{result["pct"]:.0f}%</div>
                  <div><div class="t">{message}</div>
                  <div class="s">{result["correct"]} bonne(s) réponse(s) sur {result["total"]}</div></div></div>""",
                unsafe_allow_html=True)
            if result["saved"]:
                st.caption("✅ Tentative enregistrée : elle apparaît dans ta Progression.")
            elif result["error"]:
                st.warning(f"Score non enregistré : {result['error']}")
            for i, d in enumerate(result["details"], start=1):
                opts = d.get("options") or []
                def opt_text(letter):
                    idx = "ABCD".find(letter or "")
                    return f"{letter}) {opts[idx]}" if 0 <= idx < len(opts) else (letter or "—")
                status = "ok" if d["ok"] else "ko"
                expl = f'<div class="qr-exp">💡 {esc(d["explanation"])}</div>' if d.get("explanation") else ""
                right = "" if d["ok"] else f'<div class="qr-line">Bonne réponse : <b>{esc(opt_text(d.get("answer")))}</b></div>'
                st.markdown(
                    f"""<div class="qr {status}"><div class="qr-n">{'✓' if d["ok"] else '✗'}</div><div>
                      <div class="qr-q">{i}. {esc(d["text"])}</div>
                      <div class="qr-line">Ta réponse : <b>{esc(opt_text(d["pick"]))}</b></div>{right}{expl}</div></div>""",
                    unsafe_allow_html=True)
            c1, c2, _ = st.columns([1.3, 1.3, 4])
            c1.button("Repasser le quiz", icon=":material/replay:", key="quiz_retry", on_click=retry_quiz,
                      width="stretch", type="primary")
            c2.button("Terminer", key="quiz_done", on_click=leave_quiz, width="stretch")
            return True

        # ---------- Questions : une à la fois ----------
        n = len(questions)
        step = min(st.session_state.quiz_step, n - 1)
        picks = st.session_state.quiz_picks
        nonce = st.session_state.quiz_nonce
        q = questions[step]
        answered = sum(1 for i in range(n) if picks.get(i))

        st.markdown(
            f'<div class="quiz-progress"><span>Question {step + 1} / {n}</span>'
            f'<span>{answered} / {n} répondue{"s" if answered > 1 else ""}</span></div>'
            f'<div class="quiz-bar"><span style="width:{(step + 1) / n * 100:.0f}%"></span></div>',
            unsafe_allow_html=True)

        letters = list("ABCD")[:len(q["options"])]
        labels = {l: f"{l}) {o}" for l, o in zip(letters, q["options"])}
        widget_key = f"quiz_pick_{nonce}_{step}"
        current = picks.get(step)
        with st.container(key=f"quiz_q_{nonce}_{step}"):
            st.markdown(f'<div class="qq"><span class="qq-n">{step + 1}</span>{esc(q["text"])}</div>',
                        unsafe_allow_html=True)
            st.radio(f"Question {step + 1}", letters, key=widget_key,
                     index=letters.index(current) if current in letters else None,
                     format_func=lambda l: labels[l], label_visibility="collapsed",
                     on_change=_store_pick, args=(step, widget_key))

        # Pastilles : aller directement à une question
        dots = st.columns(n, gap="small") if n <= 12 else []
        for i, col in enumerate(dots):
            state = "cur" if i == step else ("done" if picks.get(i) else "todo")
            with col, st.container(key=f"quiz_dot_{state}_{i}"):
                st.button(str(i + 1), key=f"quiz_goto_{nonce}_{i}", on_click=_quiz_goto, args=(i,),
                          width="stretch")

        prev_col, _, next_col = st.columns([1.2, 3, 1.6])
        prev_col.button("Précédent", icon=":material/arrow_back:", key="quiz_prev", disabled=step == 0,
                        on_click=_quiz_move, args=(-1,), width="stretch")
        if step < n - 1:
            next_col.button("Suivant", icon=":material/arrow_forward:", key="quiz_next", type="primary",
                            disabled=not picks.get(step), on_click=_quiz_move, args=(1,),
                            width="stretch")
        else:
            finish = next_col.button("Terminer le quiz", icon=":material/check_circle:", key="quiz_finish",
                                     type="primary", width="stretch", disabled=answered < n)
            if answered < n:
                missing = ", ".join(str(i + 1) for i in range(n) if not picks.get(i))
                st.caption(f"Il te reste à répondre aux questions : {missing}.")
            if finish:
                with st.spinner("Calcul de ton score…"):
                    st.session_state.quiz_result = save_attempt(item, [picks.get(i) for i in range(n)])
                st.rerun()
    return True


def quiz_choices():
    """Quiz passables : ceux qui contiennent des questions lisibles."""
    return [x for x in st.session_state.library if x["type"] == "Quiz" and x.get("questions")]


# =========================================================
# MongoDB — historique des conversations
# =========================================================
# Base studentai_db, collection conversations. Un document par conversation :
# { conversation_id, student_id, course_id, course_name, title, created_at, updated_at,
#   messages: [ {role, content, timestamp}, ... ] }
# La base et la collection sont créées automatiquement par MongoDB à la première insertion.
MONGO_DB_NAME = "studentai_db"
MONGO_COLLECTION = "conversations"
MAX_CONVERSATIONS = 30   # nombre de conversations listées


def _mongo_uri():
    try:
        from dotenv import load_dotenv  # facultatif, si tu utilises un fichier .env
        load_dotenv()
    except ImportError:
        pass
    for name in ("MONGODB_URI", "MONGO_URI"):
        try:
            if name in st.secrets:
                return st.secrets[name]
        except Exception:
            pass
        if os.getenv(name):
            return os.getenv(name)
    return None


@st.cache_resource(show_spinner=False)
def _mongo_collection_cached(uri):
    from pymongo import MongoClient, ASCENDING, DESCENDING
    client = MongoClient(uri, tz_aware=True, serverSelectionTimeoutMS=6000)
    collection = client[MONGO_DB_NAME][MONGO_COLLECTION]
    try:
        collection.create_index("conversation_id", unique=True)
        collection.create_index([("student_id", ASCENDING), ("updated_at", DESCENDING)])
    except Exception:
        pass  # index facultatifs : on continue même si l'utilisateur n'a pas le droit de les créer
    return collection


def mongo_collection():
    uri = _mongo_uri()
    if not uri:
        return None
    return _mongo_collection_cached(uri)


def _mongo_error(action, error):
    st.session_state.load_error = (f"MongoDB : impossible de {action}. La discussion reste disponible "
                                   f"pendant cette session. Détail : {error}")


def mongo_save_messages(conversation, new_messages):
    """Crée la conversation si besoin (upsert) et ajoute les nouveaux messages."""
    try:
        collection = mongo_collection()
        if collection is None:
            return False
        now = datetime.now(timezone.utc)
        collection.update_one(
            {"conversation_id": conversation["id"], "student_id": _student_id()},
            {
                "$setOnInsert": {"created_at": now},
                "$set": {
                    "title": conversation["title"],
                    "course_id": conversation.get("course_key"),
                    "course_name": conversation.get("course"),
                    "updated_at": now,
                },
                "$push": {"messages": {"$each": [
                    {"role": m["role"], "content": m["content"], "timestamp": now,
                     **({"quiz_key": m["quiz_key"]} if m.get("quiz_key") else {})} for m in new_messages
                ]}},
            },
            upsert=True,
        )
        return True
    except Exception as error:
        _mongo_error("enregistrer les messages", error)
        return False


def mongo_update_course(conversation):
    try:
        collection = mongo_collection()
        if collection is not None:
            collection.update_one(
                {"conversation_id": conversation["id"], "student_id": _student_id()},
                {"$set": {"course_id": conversation.get("course_key"), "course_name": conversation.get("course")}},
            )
    except Exception as error:
        _mongo_error("mettre à jour le cours de la discussion", error)


def mongo_load_messages(conversation_id):
    collection = mongo_collection()
    if collection is None:
        return []
    doc = collection.find_one({"conversation_id": conversation_id, "student_id": _student_id()},
                              {"messages": 1, "_id": 0}) or {}
    return [{"role": m.get("role", "assistant"), "content": m.get("content", ""),
             **({"quiz_key": m["quiz_key"]} if m.get("quiz_key") else {})} for m in doc.get("messages", [])]


def load_conversations():
    """Liste des anciennes conversations de l'étudiant (sans les messages, chargés à l'ouverture)."""
    uid = _student_id()
    collection = mongo_collection()
    if collection is None:
        st.session_state.conversations_loaded_for = uid
        return
    rows = (collection.find({"student_id": uid}, {"messages": 0, "_id": 0})
            .sort("updated_at", -1).limit(MAX_CONVERSATIONS))
    from_db = [{
        "id": r["conversation_id"],
        "title": r.get("title") or "Discussion",
        "course": r.get("course_name"),
        "course_key": r.get("course_id"),
        "messages": None, "saved_count": None, "in_db": True,
        "created_at": _to_dt(r.get("created_at")), "updated_at": _to_dt(r.get("updated_at")),
    } for r in rows]

    same_user = st.session_state.conversations_loaded_for in (None, uid)
    in_session = {c["id"]: c for c in st.session_state.conversations} if same_user else {}
    # Une conversation déjà ouverte dans la session garde ses messages chargés.
    merged = [in_session.pop(c["id"], c) for c in from_db]
    # Conversations de la session pas encore dans MongoDB (ex. la nouvelle discussion vide).
    st.session_state.conversations = list(in_session.values()) + merged
    if not same_user:
        st.session_state.active_conversation_id = None
        st.session_state.messages = []
        start_new_chat()
    st.session_state.conversations_loaded_for = uid


# Chargement automatique des ressources de l'utilisateur connecté (démarrage, reconnexion, actualisation).
try:
    if st.session_state.resources_loaded_for != _student_id():
        with st.spinner("Chargement de tes cours…"):
            load_user_resources()
except Exception as error:
    st.session_state.load_error = f"Impossible de charger tes cours depuis Supabase : {_db_error(error)}"
    user_id = getattr(st.session_state.get("user"), "id", None)
    st.session_state.resources_loaded_for = str(user_id) if user_id else None  # pas de nouvel essai à chaque clic

try:
    if st.session_state.conversations_loaded_for != _student_id():
        with st.spinner("Chargement de tes discussions…"):
            load_conversations()
except Exception as error:
    _mongo_error("charger tes anciennes discussions", error)
    user_id = getattr(st.session_state.get("user"), "id", None)
    st.session_state.conversations_loaded_for = str(user_id) if user_id else None


# =========================================================
# Analyse Data Science — comparaison TF-IDF / Embeddings
# Page indépendante : elle lit les cours et chunks existants,
# n'écrit rien dans Supabase ni MongoDB et ne modifie pas le RAG.
# =========================================================
DS_FRENCH_STOPWORDS = [
    # sans accents : TfidfVectorizer retire les accents avant de filtrer
    "a", "au", "aux", "avec", "ce", "ces", "cet", "cette", "dans", "de", "des", "du", "elle", "elles",
    "en", "est", "et", "etre", "eux", "il", "ils", "je", "la", "le", "les", "leur", "leurs", "lui", "ma",
    "mais", "me", "meme", "mes", "moi", "mon", "ne", "nos", "notre", "nous", "on", "ou", "par", "pas",
    "pour", "qu", "que", "qui", "sa", "se", "ses", "son", "sont", "sur", "ta", "te", "tes", "toi", "ton",
    "tu", "un", "une", "vos", "votre", "vous", "c", "d", "j", "l", "m", "n", "s", "t", "y", "ont", "comme",
    "plus", "peut", "etait", "fait", "faire", "ainsi", "donc", "aussi", "entre", "tres", "quoi",
    "quel", "quelle", "quels", "quelles", "comment", "pourquoi",
]
DS_METHODS = (("TF-IDF", "tfidf", "m-tfidf", "cos. TF-IDF"), ("Embeddings", "emb", "m-emb", "sim. sémantique"))


def _ds_metric_functions():
    """Réutilise ton evaluation.py (precision_at_k, recall_at_k) ; copie identique en secours."""
    for module_name in ("src.evaluation.evaluation", "src.evaluation", "src.rag.evaluation", "evaluation"):
        try:
            module = importlib.import_module(module_name)
            return module.precision_at_k, module.recall_at_k, module_name
        except Exception:
            continue

    def precision_at_k(retrieved_results, relevant_chunk_ids, k=3):
        ids = [r["chunk_index"] for r in retrieved_results[:k]]
        return sum(1 for i in ids if i in relevant_chunk_ids) / k if k > 0 else 0

    def recall_at_k(retrieved_results, relevant_chunk_ids, k=3):
        ids = [r["chunk_index"] for r in retrieved_results[:k]]
        hits = sum(1 for i in ids if i in relevant_chunk_ids)
        return hits / len(relevant_chunk_ids) if relevant_chunk_ids else 0

    return precision_at_k, recall_at_k, None


@st.cache_resource(show_spinner=False, max_entries=16)
def _ds_tfidf_index(chunks):
    """Index TF-IDF d'un cours (calculé une fois par contenu)."""
    from sklearn.feature_extraction.text import TfidfVectorizer
    start = perf_counter()
    vectorizer = TfidfVectorizer(lowercase=True, strip_accents="unicode", ngram_range=(1, 2),
                                 sublinear_tf=True, stop_words=DS_FRENCH_STOPWORDS)
    matrix = vectorizer.fit_transform(list(chunks))
    return vectorizer, matrix, (perf_counter() - start) * 1000


def ds_tfidf_search(chunks, question, k):
    """Recherche lexicale : similarité cosinus TF-IDF (Scikit-learn). Score original = cosinus TF-IDF."""
    vectorizer, matrix, _ = _ds_tfidf_index(tuple(chunks))
    start = perf_counter()
    scores = (matrix @ vectorizer.transform([question]).T).toarray().ravel()  # vecteurs normalisés L2 = cosinus
    order = scores.argsort()[::-1][:k]
    elapsed = (perf_counter() - start) * 1000
    return [{"chunk_index": int(i), "score": float(scores[i]), "score_source": "TF-IDF", "text": chunks[i]}
            for i in order], elapsed


def _ds_recompute_embedding_scores(results, embeddings, question):
    """Si le retriever ne renvoie pas de score : cosinus question/passage recalculé (indiqué comme tel)."""
    try:
        import numpy as np
        from src.rag.embedding_search import encode_chunks
        query = np.asarray(encode_chunks([question]))[0]
        matrix = np.asarray(embeddings)
        if matrix.ndim != 2 or matrix.shape[1] != query.shape[0]:
            return
        for r in results:
            v = matrix[r["chunk_index"]]
            denom = (np.linalg.norm(v) * np.linalg.norm(query)) or 1.0
            r["score"] = float(np.dot(v, query) / denom)
            r["score_source"] = "cosinus recalculé"
    except Exception:
        pass


def ds_embedding_search(chunks, embeddings, question, k):
    """Recherche sémantique : la fonction de ton RAG (retrieve_relevant_chunks), sur les mêmes chunks."""
    from src.rag.retriever import retrieve_relevant_chunks
    start = perf_counter()
    raw = retrieve_relevant_chunks(question, list(chunks), top_k=k, chunk_embeddings=embeddings)
    elapsed = (perf_counter() - start) * 1000

    positions = {}
    for i, text in enumerate(chunks):
        positions.setdefault(text, []).append(i)
    results, used = [], set()
    for item in raw or []:
        index, score, text = None, None, None
        if isinstance(item, dict):
            index = item.get("chunk_index", item.get("index"))
            score = item.get("score", item.get("similarity"))
            text = item.get("text") or item.get("content") or item.get("chunk")
        elif isinstance(item, (tuple, list)) and item:
            text = item[0]
            score = item[1] if len(item) > 1 else None
        else:
            text = str(item)
        if not isinstance(index, int) or not 0 <= index < len(chunks) or chunks[index] != text and text is not None:
            index = next((i for i in positions.get(text, []) if i not in used), index if isinstance(index, int) else None)
        if index is None or index in used or not 0 <= index < len(chunks):
            continue
        used.add(index)
        has_score = isinstance(score, (int, float))
        results.append({"chunk_index": int(index), "score": float(score) if has_score else None,
                        "score_source": "retriever" if has_score else None, "text": chunks[index], "raw": item})
    results = results[:k]
    if results and all(r["score"] is None for r in results):
        _ds_recompute_embedding_scores(results, embeddings, question)
    return results, elapsed


def _ds_as_retriever_item(template, result):
    """Met un passage au même format que celui renvoyé par retrieve_relevant_chunks (attendu par build_prompt)."""
    text, index, score = result["text"], result["chunk_index"], result.get("score")
    if isinstance(template, dict):
        item = dict(template)
        for key in ("text", "content", "chunk", "chunk_text", "passage"):
            if key in item:
                item[key] = text
        for key in ("chunk_index", "index"):
            if key in item:
                item[key] = index
        for key in ("score", "similarity"):
            if key in item:
                item[key] = score if score is not None else 0.0
        return item
    if isinstance(template, (tuple, list)):
        return (text, score if score is not None else 0.0)
    if isinstance(template, str):
        return text
    return {"text": text, "content": text, "chunk_index": index, "score": score if score is not None else 0.0}


def ds_prompt_passages(res, method_key):
    """Passages d'une méthode, au format exact de ton RAG, pour build_prompt."""
    template = next((r.get("raw") for r in res["emb"] if r.get("raw") is not None), None)
    if method_key == "emb" and template is not None:
        return [r["raw"] for r in res["emb"]]
    return [_ds_as_retriever_item(template, r) for r in res[method_key]]


def _ds_chunk_ids(course, chunks):
    """Identifiant stable de chaque passage : son id dans la table chunks (Supabase).

    Les passages sont relus dans le même ordre que l'Assistant (document_id, chunk_index) ;
    si l'alignement ne peut pas être vérifié, on retombe sur la position (« pos-12 »).
    """
    cache_key = (tuple(course.get("document_ids") or []), len(chunks))
    if course.get("_ds_ids_key") == cache_key:
        return course["_ds_ids"], course["_ds_ids_source"]
    ids, source = [f"pos-{i}" for i in range(len(chunks))], "position"
    try:
        rows = _fetch_in("chunks", "document_id", course.get("document_ids") or [],
                         select="id,document_id,chunk_index,content", order=("document_id", "chunk_index"))
        rows = [r for r in rows if (r.get("content") or "").strip()]
        if len(rows) == len(chunks) and all(r["content"] == c for r, c in zip(rows, chunks)):
            ids, source = [str(r["id"]) for r in rows], "supabase"
    except Exception:
        pass
    course["_ds_ids"], course["_ds_ids_source"], course["_ds_ids_key"] = ids, source, cache_key
    return ids, source


def _ds_ensure_chunks(c):
    """Charge seulement les passages du cours (rapide), sans calculer les embeddings."""
    if _has_items(c.get("chunks")):
        return
    if not c.get("document_ids"):
        raise RuntimeError("ce cours n'a aucun document enregistré.")
    rows = _fetch_in("chunks", "document_id", c["document_ids"],
                     select="document_id,chunk_index,content", order=("document_id", "chunk_index"))
    chunks = [r["content"] for r in rows if (r.get("content") or "").strip()]
    if not chunks:
        raise RuntimeError("aucun passage n'est enregistré pour ce cours.")
    c["chunks"], c["text"], c["n_chunks"] = chunks, "\n\n".join(chunks), len(chunks)
    c.setdefault("messages", [])


@st.cache_data(show_spinner=False, max_entries=32, persist="disk")
def _ds_embeddings_disk_cached(chunks):
    """Embeddings gardés sur disque : pas de recalcul après un redémarrage du serveur."""
    from src.rag.embedding_search import encode_chunks
    return encode_chunks(list(chunks))


def _ds_ensure_embeddings(c):
    if not _has_items(c.get("chunk_embeddings")):
        try:
            c["chunk_embeddings"] = _ds_embeddings_disk_cached(tuple(c["chunks"]))
        except Exception:
            c["chunk_embeddings"] = _encode_chunks_cached(tuple(c["chunks"]))
    return c["chunk_embeddings"]


# ---------- état de la page ----------
def _ds_state():
    ds = st.session_state.setdefault("ds", {})
    if "ann" not in ds:  # ancien format : on garde seulement le texte des questions
        old = ds.get("questions", [])
        ds.clear()
        ds.update({"questions": [{"id": uuid.uuid4().hex[:8], "q": q["q"]} for q in old if q.get("q")],
                   "ann": {}, "runs": {}, "answers": {}, "signature": None})
    return ds


def _ds_ann(ds, course_key, qid):
    """Annotation d'une question pour un cours : passages pertinents (chunk_id) + « aucun pertinent »."""
    return ds["ann"].setdefault(f"{course_key}|{qid}", {"relevant": [], "none": False})


def _ds_safe(value):
    return re.sub(r"[^A-Za-z0-9_-]", "_", str(value))


def _ds_add_question():
    text = (st.session_state.get("ds_new_question") or "").strip()
    ds = _ds_state()
    if text and all(q["q"] != text for q in ds["questions"]):
        ds["questions"].append({"id": uuid.uuid4().hex[:8], "q": text})
    st.session_state.ds_new_question = ""


def _ds_remove_question(qid):
    ds = _ds_state()
    ds["questions"] = [q for q in ds["questions"] if q["id"] != qid]
    ds["runs"].pop(qid, None)
    ds["answers"].pop(qid, None)
    for key in [k for k in ds["ann"] if k.endswith(f"|{qid}")]:
        ds["ann"].pop(key)


def _ds_toggle_relevant(course_key, qid, chunk_id, widget_key, none_key):
    ann = _ds_ann(_ds_state(), course_key, qid)
    rel = set(ann["relevant"])
    if st.session_state.get(widget_key):
        rel.add(chunk_id)
        ann["none"] = False
        st.session_state[none_key] = False
    else:
        rel.discard(chunk_id)
    ann["relevant"] = sorted(rel)


def _ds_toggle_none(course_key, qid, none_key, pool_keys):
    ann = _ds_ann(_ds_state(), course_key, qid)
    ann["none"] = bool(st.session_state.get(none_key))
    if ann["none"]:
        ann["relevant"] = []
        for key in pool_keys:
            st.session_state[key] = False


def _ds_chart(df_long, x, y, color, title, y_title, y_max=None):
    """Graphique en barres groupées : Plotly si disponible, sinon Altair."""
    colors = {"TF-IDF": "#EA580C", "Embeddings": "#2563EB"}
    try:
        import plotly.express as px
        fig = px.bar(df_long, x=x, y=y, color=color, barmode="group", text_auto=".2f",
                     color_discrete_map=colors, title=title, category_orders={color: list(colors)})
        fig.update_layout(height=320, margin=dict(l=10, r=10, t=50, b=10), legend_title_text="",
                          yaxis_title=y_title, xaxis_title=None, plot_bgcolor="rgba(0,0,0,0)",
                          paper_bgcolor="rgba(0,0,0,0)", font=dict(family="Inter, sans-serif"))
        if y_max:
            fig.update_yaxes(range=[0, y_max * 1.08])
        st.plotly_chart(fig, width="stretch")
    except ImportError:
        import altair as alt
        chart = alt.Chart(df_long).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
            x=alt.X(f"{x}:N", title=None), xOffset=f"{color}:N",
            y=alt.Y(f"{y}:Q", title=y_title, scale=alt.Scale(domain=[0, y_max]) if y_max else alt.Undefined),
            color=alt.Color(f"{color}:N", scale=alt.Scale(domain=list(colors), range=list(colors.values())), title=None),
            tooltip=[x, color, alt.Tooltip(f"{y}:Q", format=".3f")],
        ).properties(height=300, title=title)
        st.altair_chart(chart, width="stretch")


def _ds_metrics(top_ids, relevant, k):
    """P@K, R@K et RR@K d'une méthode, à partir du MÊME jeu de référence (chunk_id annotés pertinents).

    - numérateur commun : nombre de chunk_id pertinents présents dans le Top-K de la méthode ;
    - Precision@K = trouvés / K ;
    - Recall@K   = trouvés / nombre total de chunk_id pertinents de la question
                   (y compris ceux retrouvés seulement par l'autre méthode, ou par aucune) ;
    - RR@K       = 1 / rang du premier pertinent du Top-K (0 s'il n'y en a pas).
    """
    top = list(dict.fromkeys(top_ids))[:k]           # chunk_id uniques, ordre du classement
    found = [cid for cid in top if cid in relevant]
    rr = next((1 / rank for rank, cid in enumerate(top, start=1) if cid in relevant), 0.0)
    return {"found": len(found), "found_ids": found,
            "precision": len(found) / k if k else 0.0,
            "recall": len(found) / len(relevant) if relevant else None,
            "rr": rr}


def _ds_evaluate(ds, course_key, k, precision_at_k, recall_at_k):
    """Métriques par question et par méthode.

    Statuts :
      - « Évaluée »         : au moins un passage pertinent → incluse dans P@K, R@K et MRR ;
      - « Aucun pertinent » : l'étudiante confirme qu'aucun passage ne répond → exclue des moyennes ;
      - « À annoter »       : rien de coché → exclue des moyennes.
    Le calcul est fait ici à partir des ensembles de chunk_id, puis contrôlé avec ton evaluation.py.
    """
    rows, mismatches = [], []
    for qi, q in enumerate(ds["questions"]):
        res = ds["runs"].get(q["id"])
        if not res:
            continue
        ann = _ds_ann(ds, course_key, q["id"])
        relevant = set(ann["relevant"])                       # jeu de référence commun aux deux méthodes
        status = "Évaluée" if relevant else ("Aucun pertinent" if ann["none"] else "À annoter")
        tops = {key: [r["chunk_id"] for r in res[key]] for _, key, _, _ in DS_METHODS}
        common = set(tops["tfidf"][:k]) & set(tops["emb"][:k])
        union_found = (set(tops["tfidf"][:k]) | set(tops["emb"][:k])) & relevant
        evaluated = status == "Évaluée"
        for method, key, _, _ in DS_METHODS:
            m = _ds_metrics(tops[key], relevant, k)
            if evaluated:  # contrôle : mêmes valeurs que ton evaluation.py
                items = [{"chunk_index": cid} for cid in list(dict.fromkeys(tops[key]))]
                p_ref, r_ref = precision_at_k(items, relevant, k), recall_at_k(items, relevant, k)
                if abs(p_ref - m["precision"]) > 1e-9 or abs(r_ref - m["recall"]) > 1e-9:
                    mismatches.append(f"Q{qi + 1} {method}")
            rows.append({
                "Question": f"Q{qi + 1}", "qid": q["id"], "Texte": q["q"], "Statut": status, "Méthode": method,
                "Pertinents": len(relevant),
                f"Precision@{k}": m["precision"] if evaluated else None,
                f"Recall@{k}": m["recall"] if evaluated else None,
                "RR": m["rr"] if evaluated else None,
                "Pertinents retrouvés": m["found"],
                "Retrouvés (au moins une méthode)": len(union_found),
                "Temps (ms)": res[f"{key}_ms"],
                "Communs": len(common),
            })
    st.session_state["_ds_metric_mismatch"] = mismatches
    return rows


def render_data_science_page():
    import pandas as pd

    precision_at_k, recall_at_k, metrics_source = _ds_metric_functions()
    ds = _ds_state()

    show_hero("Analyse Data Science", "Comparaison des méthodes de recherche",
              "TF-IDF (lexicale) vs Embeddings (sémantique), sur les mêmes chunks")
    st.markdown(
        '<div class="ds-intro"><span class="m-badge m-tfidf">TF-IDF · Scikit-learn</span>'
        '<span class="vs">vs</span><span class="m-badge m-emb">Embeddings · ta recherche RAG</span>'
        '<span class="ds-note">Page d’évaluation : elle lit tes cours et passages existants, '
        'n’enregistre rien et ne modifie pas l’Assistant IA.</span></div>', unsafe_allow_html=True)

    if not st.session_state.courses:
        st.markdown('<div class="empty">Aucun cours enregistré. Importe un PDF dans l’Assistant IA, '
                    'puis reviens ici pour lancer l’expérience.</div>', unsafe_allow_html=True)
        return

    # ---------- 1. Corpus ----------
    section("1️⃣ Corpus et paramètres")
    with st.container(key="panel_ds_setup"):
        c1, c2 = st.columns([3, 1.2], vertical_alignment="bottom")
        keys = [c["key"] for c in st.session_state.courses]
        names = {c["key"]: c["name"] for c in st.session_state.courses}
        course_key = c1.selectbox("Cours analysé", keys, format_func=names.get, key="ds_course")
        k = c2.slider("K (passages retenus)", 1, 10, DS_DEFAULT_K, key="ds_k")
        course = find_course(course_key)
        try:
            _ds_ensure_chunks(course)  # mêmes chunks que l'Assistant ; embeddings calculés au lancement
        except Exception as error:
            st.error(f"Impossible de charger les passages de ce cours : {_db_error(error)}")
            return
        chunks = list(course["chunks"])
        chunk_ids, ids_source = _ds_chunk_ids(course, chunks)
        vectorizer, _, fit_ms = _ds_tfidf_index(tuple(chunks))
        avg_words = sum(len(c.split()) for c in chunks) / len(chunks)
        stats = [("Passages (chunks)", f"{len(chunks)}"), ("Mots / passage", f"{avg_words:.0f}"),
                 ("Vocabulaire TF-IDF", f"{len(vectorizer.vocabulary_):,}".replace(",", " ")),
                 ("Index TF-IDF", f"{fit_ms:.0f} ms")]
        st.markdown('<div class="kpis ds-kpis">' + "".join(
            f'<div class="kpi"><div class="kpi-v">{v}</div><div class="kpi-l">{l}</div></div>' for l, v in stats)
            + '</div>', unsafe_allow_html=True)
        st.caption(
            "Même découpage, mêmes passages et mêmes questions pour les deux méthodes. "
            + ("Passages identifiés par leur `chunk_id` Supabase. " if ids_source == "supabase"
               else "⚠️ `chunk_id` Supabase introuvable pour ce cours : passages identifiés par leur position. ")
            + (f"Métriques : `{metrics_source}`." if metrics_source else "Métriques : copie locale de evaluation.py."))

    # Les recherches dépendent du cours et de K ; les annotations (par chunk_id) sont conservées.
    signature = (course_key, k, len(chunks))
    if ds.get("signature") != signature:
        ds["signature"] = signature
        ds["runs"], ds["answers"] = {}, {}

    # ---------- 2. Questions ----------
    section("2️⃣ Questions de test")
    with st.container(key="panel_ds_questions"):
        q_col, add_col = st.columns([5, 1.2], vertical_alignment="bottom")
        q_col.text_input("Nouvelle question", key="ds_new_question",
                         placeholder="Ex. : Quels sont les avantages du stockage objet ?")
        add_col.button("Ajouter", icon=":material/add:", key="ds_add", on_click=_ds_add_question,
                       width="stretch")
        with st.expander("Importer des questions (CSV)"):
            st.caption("Colonnes : `question`, et si tu as déjà annoté : `relevant_chunk_ids` (ex. `id1;id2`) "
                       "ou `relevant_chunk_indexes` (positions, ex. `3;7`), et `no_relevant` (oui/non).")
            uploaded = st.file_uploader("Fichier CSV", type=["csv"], key="ds_csv", label_visibility="collapsed")
            if uploaded is not None and st.button("Importer ces questions", key="ds_import"):
                try:
                    df_in = pd.read_csv(uploaded, sep=None, engine="python", dtype=str).fillna("")
                    added = 0
                    for _, row in df_in.iterrows():
                        text = str(row.get("question", "")).strip()
                        if not text:
                            continue
                        q = next((x for x in ds["questions"] if x["q"] == text), None)
                        if q is None:
                            q = {"id": uuid.uuid4().hex[:8], "q": text}
                            ds["questions"].append(q)
                            added += 1
                        ann = _ds_ann(ds, course_key, q["id"])
                        ids = [x for x in re.split(r"[;,\s]+", row.get("relevant_chunk_ids", "")) if x in chunk_ids]
                        ids += [chunk_ids[int(x)] for x in re.findall(r"\d+", row.get("relevant_chunk_indexes", ""))
                                if int(x) < len(chunk_ids)]
                        if ids:
                            ann["relevant"] = sorted(set(ids))
                            ann["none"] = False
                        elif str(row.get("no_relevant", "")).strip().lower() in ("oui", "yes", "true", "1"):
                            ann["relevant"], ann["none"] = [], True
                    st.success(f"{added} question(s) ajoutée(s), annotations importées pour ce cours.")
                except Exception as error:
                    st.error(f"CSV illisible : {error}")
        if ds["questions"]:
            for qi, q in enumerate(ds["questions"]):
                ann = _ds_ann(ds, course_key, q["id"])
                status = (f"{len(ann['relevant'])} passage(s) pertinent(s)" if ann["relevant"]
                          else ("aucun passage pertinent" if ann["none"] else "à annoter"))
                t_col, r_col = st.columns([12, 1], vertical_alignment="center")
                t_col.markdown(f'<div class="ds-q"><span class="ds-q-n">Q{qi + 1}</span>{esc(q["q"])}'
                               f'<span class="ds-q-rel">{status}</span></div>', unsafe_allow_html=True)
                r_col.button("", icon=":material/close:", key=f"ds_del_{q['id']}", help="Retirer cette question",
                             on_click=_ds_remove_question, args=(q["id"],), width="stretch")
        else:
            st.caption("Ajoute des questions représentatives du cours (idéalement 10 à 15, avec des reformulations).")

        run = st.button("Lancer la comparaison", icon=":material/science:", type="primary", key="ds_run",
                        disabled=not ds["questions"])
    if run:
        if not _has_items(course.get("chunk_embeddings")):
            with st.spinner(f"Calcul des embeddings des {len(chunks)} passages (uniquement la première fois pour ce cours)…"):
                try:
                    _ds_ensure_embeddings(course)
                except Exception as error:
                    st.error(f"Impossible de calculer les embeddings : {error}")
                    return
        embeddings = course["chunk_embeddings"]
        with st.spinner("Recherche TF-IDF et Embeddings sur chaque question…"):
            for q in ds["questions"]:
                try:
                    out = {}
                    for _, key, _, _ in DS_METHODS:
                        search = ds_tfidf_search if key == "tfidf" else (
                            lambda c, qq, kk: ds_embedding_search(c, embeddings, qq, kk))
                        results, ms = search(chunks, q["q"], k)
                        for rank, r in enumerate(results, start=1):
                            r["rank"] = rank
                            r["chunk_id"] = chunk_ids[r["chunk_index"]]
                        out[key], out[f"{key}_ms"] = results, ms
                    ds["runs"][q["id"]] = out
                except Exception as error:
                    st.error(f"Erreur sur « {q['q']} » : {error}")
        st.toast("Comparaison terminée ✅")

    if not ds["runs"]:
        return

    # ---------- 3. Jugement de pertinence ----------
    section("3️⃣ Jugement de pertinence")
    st.caption("Coche les passages qui répondent vraiment à la question. Chaque passage n’apparaît qu’une fois, même "
               "s’il est retrouvé par les deux méthodes. L’annotation est enregistrée par question et par `chunk_id`, "
               "et reste valable si tu changes K. Les scores sont affichés tels que chaque méthode les calcule : "
               "un cosinus TF-IDF et une similarité sémantique n’ont pas la même échelle, ne les compare pas entre eux.")
    for qi, q in enumerate(ds["questions"]):
        res = ds["runs"].get(q["id"])
        if not res:
            continue
        ann = _ds_ann(ds, course_key, q["id"])
        found = {}  # chunk_id -> {méthode: résultat} (un passage commun = une seule ligne)
        for method, key, _, _ in DS_METHODS:
            for r in res[key]:
                found.setdefault(r["chunk_id"], {})[method] = r
        pool = sorted(found, key=lambda cid: (min(r["rank"] for r in found[cid].values()), -len(found[cid])))
        base = f"{_ds_safe(course_key)}_{q['id']}"
        none_key = f"ds_none_{base}"
        pool_keys = [f"ds_rel_{base}_{_ds_safe(cid)}" for cid in pool]

        with st.expander(f"Q{qi + 1} · {q['q']}", expanded=False):
            common = sum(1 for cid in pool if len(found[cid]) == 2)
            relevant = set(ann["relevant"])
            st.caption(f"{len(pool)} passage(s) distinct(s) retrouvé(s) · {common} commun(s) aux deux méthodes.")
            if relevant:
                # Contrôle : même jeu de référence pour les deux méthodes
                hits = {key: len(set(r["chunk_id"] for r in res[key][:k]) & relevant) for _, key, _, _ in DS_METHODS}
                st.markdown(
                    f'<div class="ds-check"><span><b>{len(relevant)}</b> passage(s) pertinent(s)</span>'
                    f'<span class="m-badge m-tfidf">TF-IDF : {hits["tfidf"]} / {len(relevant)} retrouvé(s)</span>'
                    f'<span class="m-badge m-emb">Embeddings : {hits["emb"]} / {len(relevant)} retrouvé(s)</span></div>',
                    unsafe_allow_html=True)
                hidden = relevant - set(pool)
                if hidden:
                    st.caption(f"{len(hidden)} passage(s) pertinent(s) annoté(s) auparavant ne figure(nt) dans aucun "
                               f"Top-{k} actuel : ils restent comptés dans le dénominateur du Recall.")
                ann["none"] = False
                st.session_state[none_key] = False
            else:
                st.session_state[none_key] = ann["none"]
                st.checkbox("Aucun passage du cours ne répond à cette question", key=none_key,
                            on_change=_ds_toggle_none, args=(course_key, q["id"], none_key, pool_keys))
            for cid, widget_key in zip(pool, pool_keys):
                by_method = found[cid]
                badges = ""
                for method, _, css, score_label_txt in DS_METHODS:
                    r = by_method.get(method)
                    if r:
                        score_txt = (f" · {score_label_txt} {r['score']:.3f}" if isinstance(r.get("score"), float) else "")
                        if r.get("score_source") == "cosinus recalculé":
                            score_txt += "*"
                        badges += f'<span class="m-badge {css}">{method} · rang {r["rank"]}{score_txt}</span>'
                any_r = next(iter(by_method.values()))
                cb_col, txt_col = st.columns([1.1, 8], vertical_alignment="top")
                st.session_state[widget_key] = cid in ann["relevant"]
                cb_col.checkbox("Pertinent", key=widget_key, on_change=_ds_toggle_relevant,
                                args=(course_key, q["id"], cid, widget_key, none_key))
                txt = any_r["text"]
                txt_col.markdown(
                    f'<div class="ds-chunk"><div class="ds-chunk-head">chunk_id <code>{esc(cid)}</code>'
                    f'<span class="ds-pos">position {any_r["chunk_index"]}</span>{badges}</div>'
                    f'{esc(txt[:420])}{"…" if len(txt) > 420 else ""}</div>', unsafe_allow_html=True)
            if any(r.get("score_source") == "cosinus recalculé" for r in res["emb"]):
                st.caption("* Ta fonction de recherche ne renvoie pas de score : similarité cosinus recalculée "
                           "à partir des embeddings, à titre indicatif.")

            # Qualité des réponses générées (facultatif : 2 appels à Gemini)
            if st.button("Comparer les réponses générées", icon=":material/auto_awesome:", key=f"ds_ans_{q['id']}"):
                from src.rag.prompt_builder import build_prompt
                from src.rag.llm_client import generate_response
                with st.spinner("Gemini génère une réponse avec chaque méthode…"):
                    try:
                        ds["answers"][q["id"]] = {
                            m: generate_response(build_prompt(q["q"], ds_prompt_passages(res, key)))
                            for m, key, _, _ in DS_METHODS}
                    except Exception as error:
                        st.error(f"Génération impossible : {error}")
            if q["id"] in ds["answers"]:
                a1, a2 = st.columns(2)
                for col, (m, _, css, _) in zip((a1, a2), DS_METHODS):
                    with col.container(key=f"panel_ds_answer_{q['id']}_{m[:2]}"):
                        st.markdown(f'<span class="m-badge {css}">Réponse · {m}</span>', unsafe_allow_html=True)
                        st.markdown(ds["answers"][q["id"]][m])

    # ---------- 4. Résultats ----------
    rows = _ds_evaluate(ds, course_key, k, precision_at_k, recall_at_k)
    df = pd.DataFrame(rows)
    p_col, r_col = f"Precision@{k}", f"Recall@{k}"
    n_total = df["qid"].nunique()
    n_eval = df.loc[df["Statut"] == "Évaluée", "qid"].nunique()
    n_none = df.loc[df["Statut"] == "Aucun pertinent", "qid"].nunique()
    n_todo = df.loc[df["Statut"] == "À annoter", "qid"].nunique()

    section("4️⃣ Résultats")
    st.markdown(
        f'<div class="ds-status"><span><b>{n_eval}</b> évaluée(s)</span>'
        f'<span><b>{n_none}</b> sans passage pertinent</span><span><b>{n_todo}</b> à annoter</span>'
        f'<span>sur <b>{n_total}</b> question(s)</span></div>', unsafe_allow_html=True)
    if n_eval == 0:
        st.info("Coche au moins un passage pertinent pour une question afin de calculer Precision@K, Recall@K et MRR. "
                "Les questions marquées « aucun passage pertinent » sont comptées à part : elles ne faussent pas les moyennes.")
        return

    evaluated = df[df["Statut"] == "Évaluée"]
    means = evaluated.groupby("Méthode")[[p_col, r_col, "RR"]].mean().rename(columns={"RR": "MRR"})
    times = df.groupby("Méthode")["Temps (ms)"].median()

    cards = []
    for method, _, css, _ in DS_METHODS:
        if method in means.index:
            cards.append(
                f'<div class="kpi ds-method"><span class="m-badge {css}">{method}</span>'
                f'<div class="ds-trio ds-quad"><div><div class="kpi-v">{means.loc[method, p_col]:.2f}</div><div class="kpi-l">{p_col}</div></div>'
                f'<div><div class="kpi-v">{means.loc[method, r_col]:.2f}</div><div class="kpi-l">{r_col}</div></div>'
                f'<div><div class="kpi-v">{means.loc[method, "MRR"]:.2f}</div><div class="kpi-l">MRR@{k}</div></div>'
                f'<div><div class="kpi-v">{times.get(method, 0):.3g}</div><div class="kpi-l">ms (médiane)</div></div></div></div>')
    st.markdown('<div class="ds-methods">' + "".join(cards) + '</div>', unsafe_allow_html=True)
    st.caption(f"Moyennes (macro) sur les {n_eval} question(s) évaluée(s) ; les questions sans passage pertinent "
               f"({n_none}) et non annotées ({n_todo}) sont exclues. Temps : médiane sur les {n_total} question(s). "
               "MRR = moyenne de 1 / rang du premier passage pertinent.")

    # Tableau comparatif par question
    with st.container(key="panel_ds_table"):
        st.markdown('<div class="panel-title">📋 Tableau comparatif par question</div>', unsafe_allow_html=True)
        wide_rows = {}
        for row in rows:
            w = wide_rows.setdefault(row["qid"], {"Question": row["Question"], "Texte": row["Texte"],
                                                   "Statut": row["Statut"], "Pertinents": row["Pertinents"]})
            for metric in (p_col, r_col, "RR", "Temps (ms)"):
                w[f"{metric} · {row['Méthode']}"] = row[metric]
            w[f"Retrouvés · {row['Méthode']}"] = row["Pertinents retrouvés"]
            w["Retrouvés (union)"] = row["Retrouvés (au moins une méthode)"]
            w["Communs"] = row["Communs"]
        order = ["Question", "Texte", "Statut", "Pertinents", "Retrouvés · TF-IDF", "Retrouvés · Embeddings",
                 "Retrouvés (union)"]
        for metric in (p_col, r_col, "RR", "Temps (ms)"):
            order += [f"{metric} · TF-IDF", f"{metric} · Embeddings"]
        wide = pd.DataFrame(list(wide_rows.values()))[order + ["Communs"]]
        config = {"Texte": st.column_config.TextColumn("Question (texte)", width="medium"),
                  "Pertinents": st.column_config.NumberColumn("Pertinents (référence)"),
                  "Retrouvés · TF-IDF": st.column_config.NumberColumn(f"Retrouvés TF-IDF (top-{k})"),
                  "Retrouvés · Embeddings": st.column_config.NumberColumn(f"Retrouvés Embeddings (top-{k})"),
                  "Retrouvés (union)": st.column_config.NumberColumn("Retrouvés par au moins une"),
                  "Communs": st.column_config.NumberColumn(f"Passages communs (top-{k})")}
        for metric in (p_col, r_col, "RR"):
            for method in ("TF-IDF", "Embeddings"):
                config[f"{metric} · {method}"] = st.column_config.ProgressColumn(
                    f"{'RR (1/rang)' if metric == 'RR' else metric} · {method}", min_value=0, max_value=1, format="%.2f")
        for method in ("TF-IDF", "Embeddings"):
            config[f"Temps (ms) · {method}"] = st.column_config.NumberColumn(f"ms · {method}", format="%.3f")
        st.dataframe(wide, hide_index=True, width="stretch", column_config=config)
        st.caption(f"Recall@{k} = pertinents retrouvés par la méthode / pertinents de référence de la question "
                   f"(les mêmes pour les deux méthodes). Precision@{k} = pertinents retrouvés / {k}.")
        if st.session_state.get("_ds_metric_mismatch"):
            st.warning("Écart avec evaluation.py sur : " + ", ".join(st.session_state["_ds_metric_mismatch"])
                       + ". Les valeurs affichées sont celles calculées sur le jeu de référence commun.")

        with st.expander("Détail des passages retrouvés (rang, score original, méthode, pertinence)"):
            detail = []
            for qi, q in enumerate(ds["questions"]):
                res = ds["runs"].get(q["id"])
                if not res:
                    continue
                relevant = set(_ds_ann(ds, course_key, q["id"])["relevant"])
                for method, key, _, label in DS_METHODS:
                    for r in res[key]:
                        detail.append({"Question": f"Q{qi + 1}", "Méthode": method, "Rang": r["rank"],
                                       "chunk_id": r["chunk_id"], "Position": r["chunk_index"],
                                       "Score original": r.get("score"),
                                       "Type de score": label + (" (recalculé)" if r.get("score_source") == "cosinus recalculé" else ""),
                                       "Pertinent": r["chunk_id"] in relevant})
            detail_df = pd.DataFrame(detail)
            st.dataframe(detail_df, hide_index=True, width="stretch",
                         column_config={"Score original": st.column_config.NumberColumn(format="%.4f")})
            st.caption("Les scores servent à classer les passages **à l’intérieur** d’une méthode. Leur échelle dépend "
                       "de la méthode : on compare donc les classements et les métriques, pas les scores bruts.")

        e1, e2, e3, _ = st.columns([1.3, 1.5, 1.5, 2])
        e1.download_button("Métriques (.csv)", df.drop(columns=["qid"]).to_csv(index=False).encode("utf-8"),
                           "metriques_tfidf_embeddings.csv", icon=":material/download:", key="ds_dl_results",
                           width="stretch")
        e2.download_button("Passages (.csv)", detail_df.to_csv(index=False).encode("utf-8"),
                           "passages_tfidf_embeddings.csv", icon=":material/download:", key="ds_dl_passages",
                           width="stretch")
        test_set = pd.DataFrame([{
            "question": q["q"],
            "relevant_chunk_ids": ";".join(_ds_ann(ds, course_key, q["id"])["relevant"]),
            "no_relevant": "oui" if _ds_ann(ds, course_key, q["id"])["none"] else "non"} for q in ds["questions"]])
        e3.download_button("Jeu de test annoté (.csv)", test_set.to_csv(index=False).encode("utf-8"),
                           "jeu_de_test_studentai.csv", icon=":material/download:", key="ds_dl_testset",
                           width="stretch")

    # Graphiques
    def per_question(metric):
        sub = evaluated[["Question", "Méthode", metric]].copy()
        return sub.sort_values("Question", key=lambda s: s.str[1:].astype(int))

    g1, g2 = st.columns(2, gap="medium")
    with g1, st.container(key="panel_ds_chart_p"):
        _ds_chart(per_question(p_col), "Question", p_col, "Méthode", f"{p_col} par question", p_col, 1)
    with g2, st.container(key="panel_ds_chart_r"):
        _ds_chart(per_question(r_col), "Question", r_col, "Méthode", f"{r_col} par question", r_col, 1)
    g3, g4 = st.columns(2, gap="medium")
    with g3, st.container(key="panel_ds_chart_mean"):
        long = means.reset_index().melt(id_vars="Méthode", var_name="Métrique", value_name="Valeur")
        _ds_chart(long, "Métrique", "Valeur", "Méthode", f"Moyennes sur {n_eval} question(s) évaluée(s)", "Score (0–1)", 1)
    with g4, st.container(key="panel_ds_chart_time"):
        t = df[["Question", "Méthode", "Temps (ms)"]].sort_values("Question", key=lambda s: s.str[1:].astype(int))
        _ds_chart(t, "Question", "Temps (ms)", "Méthode", "Temps de recherche par question", "ms")

    # ---------- 5. Conclusion ----------
    section("5️⃣ Conclusion de l’expérience")
    if {"TF-IDF", "Embeddings"} <= set(means.index):
        dp = means.loc["Embeddings", p_col] - means.loc["TF-IDF", p_col]
        dr = means.loc["Embeddings", r_col] - means.loc["TF-IDF", r_col]
        dm = means.loc["Embeddings", "MRR"] - means.loc["TF-IDF", "MRR"]
        piv = evaluated.pivot_table(index="Question", columns="Méthode", values=[p_col, r_col, "RR"])
        emb_wins = tf_wins = ties = 0
        for _, row in piv.iterrows():
            e = (row[(p_col, "Embeddings")], row[(r_col, "Embeddings")], row[("RR", "Embeddings")])
            t_ = (row[(p_col, "TF-IDF")], row[(r_col, "TF-IDF")], row[("RR", "TF-IDF")])
            emb_wins += e > t_
            tf_wins += t_ > e
            ties += e == t_
        fmt = lambda v: f"{'+' if v >= 0 else ''}{v:.2f}"
        if max(abs(dp), abs(dr), abs(dm)) < 0.05:
            verdict = "Les deux méthodes obtiennent des résultats très proches."
        elif (dp + dr + dm) > 0:
            verdict = "La recherche sémantique (Embeddings) retrouve davantage de passages pertinents."
        else:
            verdict = "La recherche lexicale (TF-IDF) retrouve davantage de passages pertinents."
        if n_eval < 5:
            reliability = f"⚠️ Avec {n_eval} question(s) évaluée(s), ce résultat est très indicatif : vise 10 à 15 questions."
        elif n_eval < 15:
            reliability = f"Résultat indicatif sur {n_eval} questions évaluées ; 15 questions ou plus le rendraient plus robuste."
        else:
            reliability = f"Résultat établi sur {n_eval} questions évaluées."
        t_tf, t_emb = times.get("TF-IDF", 0), times.get("Embeddings", 0)
        faster = "TF-IDF" if t_tf <= t_emb else "Embeddings"
        overlap = df.groupby("qid")["Communs"].first().mean() / k
        st.markdown(
            f'<div class="ds-conclusion"><p><b>Résultat :</b> {verdict}</p>'
            f'<p>Écarts moyens (Embeddings − TF-IDF) sur {n_eval} question(s) : {p_col} <b>{fmt(dp)}</b>, '
            f'{r_col} <b>{fmt(dr)}</b>, MRR@{k} <b>{fmt(dm)}</b>.</p>'
            f'<p>Question par question : Embeddings meilleur sur <b>{emb_wins}</b>, TF-IDF sur <b>{tf_wins}</b>, '
            f'égalité sur <b>{ties}</b> (comparaison de la précision, puis du rappel, puis du rang du premier pertinent).</p>'
            f'<p>Les deux méthodes partagent en moyenne <b>{overlap:.0%}</b> de leurs {k} passages : '
            f'{"elles retrouvent souvent les mêmes passages." if overlap >= 0.5 else "elles retrouvent des passages assez différents."}</p>'
            f'<p><b>Temps :</b> {faster} est la plus rapide en médiane ({min(t_tf, t_emb):.3g} ms contre {max(t_tf, t_emb):.3g} ms).</p>'
            + (f'<p>{n_none} question(s) sans passage pertinent dans le cours : aucune méthode ne pouvait y répondre, '
               'elles sont exclues des moyennes.</p>' if n_none else "")
            + (f'<p>{n_todo} question(s) restent à annoter.</p>' if n_todo else "")
            + f'<p class="small">{reliability} Les scores bruts (cosinus TF-IDF, similarité sémantique) ne sont pas '
              'comparés entre eux : seuls les classements et les métriques de pertinence le sont.</p></div>',
            unsafe_allow_html=True)
    a_col, b_col = st.columns(2, gap="medium")
    with a_col, st.container(key="panel_ds_tfidf_pros"):
        st.markdown('<span class="m-badge m-tfidf">TF-IDF — recherche lexicale</span>', unsafe_allow_html=True)
        st.markdown("- ✅ Très rapide, léger, explicable (mots en commun)\n"
                    "- ✅ Efficace quand la question reprend les termes exacts du cours\n"
                    "- ❌ Ne comprend ni les synonymes ni les reformulations\n"
                    "- ❌ Sensible à l’orthographe et au vocabulaire employé")
    with b_col, st.container(key="panel_ds_emb_pros"):
        st.markdown('<span class="m-badge m-emb">Embeddings — recherche sémantique</span>', unsafe_allow_html=True)
        st.markdown("- ✅ Comprend le sens : synonymes, paraphrases, questions formulées autrement\n"
                    "- ✅ Méthode utilisée par défaut dans l’Assistant IA (RAG)\n"
                    "- ❌ Plus coûteuse (modèle à charger, vecteurs à calculer)\n"
                    "- ❌ Moins explicable ; peut remonter des passages proches mais hors sujet")


# =========================================================
# Barre latérale — clic direct, sans boutons
# =========================================================
with st.sidebar:
    st.markdown(
        f"""<div class="brand">{image_as_html(LOGO_PATH, 96)}
        <div class="brand-name">Student<span>AI</span></div>
        <div class="brand-caption">Learn • Ask • Grow</div></div>""",
        unsafe_allow_html=True,
    )
    st.radio(
        "Navigation",
        list(PAGES),
        key="current_page",
        label_visibility="collapsed",
        format_func=lambda p: f"{PAGES[p]}  {p}",
    )
    initials = "".join(w[0] for w in USER_NAME.split()[:2]).upper()
    st.markdown(
        f"""<div class="side-sep"></div>
        <div class="side-motivation"><span class="cap">🎓</span><span>Apprendre aujourd’hui,<br>réussir demain ! ✨</span></div>
        <div class="user-card"><div class="avatar">{esc(initials)}</div>
          <div><div class="name">{esc(USER_NAME)}</div><div class="role">{esc(USER_ROLE)}</div></div></div>""",
        unsafe_allow_html=True,
    )
    if st.button("Déconnexion", key="logout_button", icon=":material/logout:", width="stretch"):
        try:
            logout_user()
        except Exception:
            # La session locale est tout de même fermée si l'appel réseau échoue.
            pass
        for k in list(defaults) + ["action_pills"] + [k for k in st.session_state if str(k).startswith("course_pick_")]:
            if k == "_supabase_client":
                continue
            st.session_state.pop(k, None)
        clear_session()
        st.session_state.auth_page = "login"
        st.rerun()

page = st.session_state.current_page

if st.session_state.load_error:
    err_col, btn_col = st.columns([8, 1.4], vertical_alignment="center")
    err_col.warning(st.session_state.load_error)
    btn_col.button("Fermer", key="close_load_error", on_click=lambda: st.session_state.update(load_error=None))

# =========================================================
# Barre du haut — recherche + notifications
# =========================================================
with st.container(key="topbar"):
    s_col, _ = st.columns([5, 4.5], vertical_alignment="center")
    with s_col:
        query = st.text_input("Rechercher", placeholder="🔍  Rechercher un cours…",
                              label_visibility="collapsed", key="search")

if query:
    hits = [c for c in st.session_state.courses if query.lower() in c["name"].lower()]
    with st.container(key="panel_search"):
        st.markdown(f"**Résultats pour « {esc(query)} »**")
        if hits:
            for c in hits:
                st.button(f"📘 {c['name']}", key=f"hit_{c['key']}", on_click=open_course, args=(c["key"],))
        else:
            st.caption("Aucun cours trouvé.")


BOOK_THUMB = ('<svg width="80" height="54" viewBox="0 0 80 54" aria-hidden="true">'
              '<rect x="12" y="38" width="56" height="10" rx="3" fill="#1D4ED8"/>'
              '<rect x="16" y="29" width="50" height="10" rx="3" fill="#7FA8F5"/>'
              '<rect x="14" y="20" width="52" height="10" rx="3" fill="#FFFFFF"/>'
              '<path d="M40 4 L60 11 L40 18 L20 11 Z" fill="#0F2148"/><circle cx="40" cy="11" r="2" fill="#F5B544"/>'
              '<path d="M40 11 Q52 13 56 16 V22" stroke="#F5B544" stroke-width="1.6" fill="none"/></svg>')


def course_tile(c, key):
    with st.container(key=f"tile_course_{key}"):
        st.markdown(
            f"""<div class="course"><div class="course-thumb">{BOOK_THUMB}</div>
            <div><div class="course-name">{esc(c['name'])}</div>
            <div class="course-meta">Importé {ago(c['loaded'])} · {c.get('n_chunks') or '—'} passages · {len(c.get('messages') or []) // 2} échange(s)</div></div>
            <span class="play">{icon('play', 18)}</span></div>""",
            unsafe_allow_html=True,
        )
        st.button(f"Ouvrir {c['name']} dans l’assistant", key=f"open_{key}", on_click=open_course, args=(c["key"],))


def progress_panel():
    done = weekly_count()
    pct = min(100, round(done / WEEKLY_GOAL * 100))
    r = 54
    circ = 2 * 3.1416 * r
    n_courses, n_questions, n_quiz = counts()
    with st.container(key="panel_progress"):
        st.markdown(
            f"""<div class="panel-title">{icon('chart', 20, 'var(--blue)')} Ma progression</div>
            <div class="ring-wrap"><svg width="150" height="150" viewBox="0 0 140 140" role="img" aria-label="Objectif de la semaine : {pct}%">
              <defs><linearGradient id="rg" x1="0" x2="1"><stop offset="0" stop-color="#2F6FE0"/><stop offset="1" stop-color="#5B93F0"/></linearGradient></defs>
              <circle cx="70" cy="70" r="{r}" fill="none" stroke="#E6EFFF" stroke-width="13"/>
              <circle cx="70" cy="70" r="{r}" fill="none" stroke="url(#rg)" stroke-width="13" stroke-linecap="round"
                stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ * (1 - pct / 100):.1f}" transform="rotate(-90 70 70)"/>
              <text x="70" y="72" text-anchor="middle" class="ring-label">{pct}%</text>
              <text x="70" y="92" text-anchor="middle" class="ring-sub">{done} / {WEEKLY_GOAL} activités</text></svg>
            </div>
            <div style="text-align:center;font-size:.78rem;color:var(--muted);margin-top:-.2rem">Objectif de la semaine
            </div>
            <div class="stats">
              <div class="stat"><div class="v">{n_courses}</div><div class="l">Cours</div></div>
              <div class="stat"><div class="v">{n_questions}</div><div class="l">Questions</div></div>
              <div class="stat"><div class="v">{n_quiz}</div><div class="l">Quiz passés</div></div>
            </div>""",
            unsafe_allow_html=True,
        )


def all_activity():
    passed = [{"icon": "trophy", "tone": "orange", "title": f"Quiz passé · {a['pct']:.0f}%",
               "sub": a["course"], "ts": a["ts"]} for a in st.session_state.attempts]
    return sorted(st.session_state.activity + passed, key=lambda a: a["ts"], reverse=True)


def activity_panel(limit=4):
    rows = "".join(
        f"""<div class="act"><div class="act-ic tone-{a['tone']}">{icon(a['icon'], 17)}</div>
        <div><div class="t">{esc(a['title'])}</div><div class="s">{esc(a['sub'])} · {ago(a['ts'])}</div></div></div>"""
        for a in all_activity()[:limit]
    ) or '<div class="tip">Tes activités apparaîtront ici.</div>'
    with st.container(key="panel_activity"):
        st.markdown(f'<div class="panel-title">{icon("clock", 20, "var(--blue)")} Activités récentes</div>{rows}',
                    unsafe_allow_html=True)


# =========================================================
# Accueil — tableau de bord
# =========================================================
if page == "Accueil":
    main, side = st.columns([3.1, 1.2], gap="medium")
    with main:
        with st.container(key="hero"):
            left, right = st.columns([1.35, 1], vertical_alignment="center")
            with left:
                st.markdown(
                    f"""<div class="hero-title">Bonjour {esc(USER_NAME.split()[0])} ! 👋</div>
                    <div class="hero-sub">Bienvenue sur Student<span>AI</span></div>
                    <div class="hero-desc">Ton assistant intelligent pour apprendre plus facilement.</div>""",
                    unsafe_allow_html=True,
                )
                st.button("Importer un cours PDF", icon=":material/upload_file:", type="primary",
                          key="hero_cta", on_click=go, args=("Assistant IA",))
            with right:
                st.markdown(hero_image_html(), unsafe_allow_html=True)

        section("🚀 Accès rapide")
        tiles = [
            ("resume", "file", "#2563EB", "Résumé", "Un résumé clair de ton cours", ("Assistant IA", "Résumé")),
            ("quiz", "quiz", "#7C3AED", "Quiz", "Teste tes connaissances", ("Assistant IA", "Quiz")),
            ("chat", "chat", "#16A34A", "Assistant IA", "Pose tes questions", ("Assistant IA", None)),
            ("prog", "chart", "#EA580C", "Progression", "Vois où tu en es", ("Progression", None)),
        ]
        for col, (k, ic, color, title, desc, target) in zip(st.columns(4, gap="small"), tiles):
            with col:
                with st.container(key=f"tile_{k}"):
                    st.markdown(
                        f"""<div class="tile-top"><div class="tile-ic">{icon(ic, 21, color)}</div>
                        <span class="chev">{icon('chev', 15)}</span></div>
                        <div class="tile-title">{title}</div><div class="tile-desc">{desc}</div>""",
                        unsafe_allow_html=True,
                    )
                    st.button(title, key=f"go_{k}", on_click=go, args=target)

        section("⭐ Mes cours récents")
        if st.session_state.courses:
            for i, c in enumerate(st.session_state.courses[:3]):
                course_tile(c, f"home{i}")
        else:
            st.markdown(f'<div class="empty">{BOOK_THUMB}<div><b>Aucun cours pour le moment</b>'
                        'Importe ton premier PDF dans l’Assistant IA pour commencer à réviser.</div></div>',
                        unsafe_allow_html=True)

    with side:
        progress_panel()
        activity_panel()
        st.markdown(f'<div class="cheer">{icon("trophy", 22, "var(--gold)")} Tu es sur la bonne voie !</div>',
                    unsafe_allow_html=True)

# =========================================================
# Assistant IA — documents + discussion au même endroit
# =========================================================
elif page == "Assistant IA":
    # Résumé / Quiz demandé depuis l'accueil sans cours choisi : on prend le plus récent.
    if st.session_state.pending_action and not st.session_state.course_text and st.session_state.courses:
        if safe_activate(st.session_state.courses[0]["key"], load_messages=False):
            _link_course_to_conversation()

    main, side = st.columns([3.3, 1], gap="medium")

    with main:
        with st.container(key="assistant"):
            badge = (f'<span class="badge">{icon("book", 15)} {esc(st.session_state.course_name)}</span>'
                     if st.session_state.course_name else '<span class="badge off">Aucun cours sélectionné</span>')
            st.markdown(
                f"""<div class="as-head">{image_as_html(LOGO_PATH, 44)}<div><h2>Assistant IA</h2>
                <div class="hint">Joins ton cours avec le bouton ＋, puis clique sur Résumé ou Quiz, ou pose ta question.</div></div>{badge}</div>""",
                unsafe_allow_html=True,
            )
            if st.button(
                "＋ Nouveau chat",
                key="new_chat_button",
                width="stretch"
            ):
                start_new_chat()
                st.rerun()

            def on_action():
                choice = st.session_state.action_pills
                if choice:
                    st.session_state.pending_action = choice.split(" ", 1)[1]
                st.session_state.action_pills = None

            st.pills(
                "Actions", ["📄 Résumé", "🧠 Quiz"], key="action_pills", on_change=on_action,
                label_visibility="collapsed", disabled=not st.session_state.course_text,
            )

            chat_box = st.container(height=400, key="chat_box")
            with chat_box:
                if not st.session_state.messages:
                    with st.chat_message("assistant", avatar=str(LOGO_PATH) if LOGO_PATH.exists() else "🦉"):
                        if st.session_state.course_name:
                            st.markdown(f"Le cours **{st.session_state.course_name}** est prêt ✅. "
                                        "Clique sur **Résumé** ou **Quiz**, ou pose-moi une question.")
                        else:
                            st.markdown("**Bonjour ! 👋** Choisis un cours dans **Mes cours** à droite, "
                                        "ou joins un PDF avec le bouton ＋ en bas pour commencer.")
                for mi, m in enumerate(st.session_state.messages):
                    with st.chat_message(m["role"], avatar=(str(LOGO_PATH) if LOGO_PATH.exists() else "🦉")
                                         if m["role"] == "assistant" else None):
                        st.markdown(m["content"])
                        quiz_key = m.get("quiz_key")
                        if quiz_key and any(library_key(x) == quiz_key for x in st.session_state.library):
                            st.button("Passer le quiz", icon=":material/play_arrow:", type="primary",
                                      key=f"chat_take_{mi}", on_click=start_quiz, args=(quiz_key, "Progression"))

                # Résumé / Quiz demandé (pastilles, page Quiz ou tuile d'accueil)
                action = st.session_state.pending_action
                if action and st.session_state.course_text:
                    st.session_state.pending_action = None
                    label = "Génère un résumé du cours." if action == "Résumé" else "Génère un quiz sur le cours."
                    st.session_state.messages.append({"role": "user", "content": label})
                    with st.chat_message("user"):
                        st.markdown(label)
                    with st.chat_message("assistant", avatar=str(LOGO_PATH) if LOGO_PATH.exists() else "🦉"):
                        with st.spinner("StudentAI prépare ta réponse…"):
                            note = ""
                            try:
                                result = generate_course_content(action)
                                questions = []
                                try:
                                    if action == "Résumé":
                                        db_id = save_summary(result)
                                    else:
                                        db_id, questions = save_quiz(result)
                                    note = "\n\n✅ _Enregistré dans ta Bibliothèque._"
                                except Exception as save_error:
                                    db_id = None
                                    note = (f"\n\n⚠️ _Non enregistré dans Supabase : {_db_error(save_error)}. "
                                            "Il reste disponible dans la Bibliothèque pendant cette session, avec un "
                                            "bouton pour réessayer l’enregistrement._")
                                    if action == "Quiz":
                                        questions = parse_quiz(result)
                                st.session_state.library.insert(0, {
                                    "type": action, "course": st.session_state.course_name,
                                    "course_id": st.session_state.course_id, "questions": questions,
                                    "document_id": st.session_state.document_id,
                                    "content": result, "ts": datetime.now(), "db_id": db_id})
                                log("quiz" if action == "Quiz" else "file",
                                    "green" if action == "Quiz" else "blue",
                                    "Quiz généré" if action == "Quiz" else "Résumé généré",
                                    st.session_state.course_name)
                            except Exception as error:
                                result = f"Une erreur est survenue pendant le traitement : {error}"
                    if action == "Quiz" and st.session_state.library and st.session_state.library[0].get("questions") \
                            and st.session_state.library[0]["content"] == result:
                        # Les bonnes réponses ne sont pas affichées dans la discussion : le quiz se passe à part.
                        quiz_item = st.session_state.library[0]
                        count = len(quiz_item["questions"])
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": (f"🧠 **Ton quiz de {count} question{'s' if count > 1 else ''} est prêt** "
                                        f"sur « {st.session_state.course_name} ». Les réponses sont masquées : "
                                        "passe-le pour obtenir ton score et la correction." + note),
                            "quiz_key": library_key(quiz_item),
                        })
                    else:
                        st.session_state.messages.append({"role": "assistant", "content": result + note})
                    save_current_conversation()
                    st.rerun()
                elif action:
                    st.session_state.pending_action = None

            sent = st.chat_input(
                "Pose une question ou joins un PDF…",
                accept_file=True,
                file_type=["pdf"],
                key="assistant_chat_input",
            )
            if sent:
                # Si on ajoute un PDF à une discussion déjà commencée,
                # on conserve l'ancienne discussion et on ouvre une nouvelle.
                started_new_chat_for_upload = False

                for f in sent.files:
                    if st.session_state.messages and not started_new_chat_for_upload:
                        start_new_chat()
                        started_new_chat_for_upload = True

                    with st.spinner(f"Lecture de « {f.name} » et préparation du cours…"):
                        try:
                            n = add_uploaded_pdf(f)
                            persistence = register_loaded_course(f.name, n, f)

                            # Associer le nouveau cours à la discussion active.
                            _link_course_to_conversation()

                            st.session_state.messages.append({"role": "assistant", "content":
                                f"📎 **{st.session_state.course_name}** est chargé ({n} passages préparés) et enregistré dans Supabase. "
                                "Le PDF est stocké dans `course-pdfs`, et ses informations ainsi que ses passages sont sauvegardés dans la base. "
                                "Clique sur **Résumé** ou **Quiz**, ou pose ta question."})
                        except Exception as error:
                            st.session_state.messages.append({"role": "assistant", "content":
                                f"Impossible de traiter « {f.name} » : {error}"})

                text = (sent.text or "").strip()
                if text:
                    st.session_state.messages.append({"role": "user", "content": text})
                    if not st.session_state.chunks:
                        response_text = ("Choisis d’abord un cours dans **Mes cours** à droite, "
                                         "ou joins un PDF avec le bouton ＋, puis repose ta question.")
                    else:
                        with st.spinner("StudentAI prépare une réponse…"):
                            try:
                                response_text = answer_question(text)
                                log("chat", "blue", "Question posée", st.session_state.course_name)
                            except Exception as error:
                                response_text = f"Une erreur est survenue pendant le traitement : {error}"
                    st.session_state.messages.append({"role": "assistant", "content": response_text})

                save_current_conversation()
                st.rerun()

    with side:
        with st.container(key="panel_history"):
            st.markdown(
                '<div class="panel-title">💬 Mes discussions</div>',
                unsafe_allow_html=True
            )

            # On n'affiche pas les discussions vides, sauf celle qui est ouverte.
            visible = [
                c for c in st.session_state.conversations
                if c["id"] == st.session_state.active_conversation_id or c.get("in_db") or c.get("messages")
            ]
            if visible:
                for conversation in visible[:MAX_CONVERSATIONS]:
                    active = conversation["id"] == st.session_state.active_conversation_id
                    label = ("✓ " if active else "") + conversation["title"]
                    when = conversation.get("updated_at")
                    help_text = " · ".join(filter(None, [
                        conversation.get("course"),
                        f"{when:%d/%m %H:%M}" if isinstance(when, datetime) else None,
                    ])) or None
                    conv_col, conv_del_col = st.columns([4.2, 1], gap="small", vertical_alignment="center")
                    conv_col.button(
                        label,
                        key=f"conversation_{conversation['id']}",
                        on_click=open_conversation,
                        args=(conversation["id"],),
                        width="stretch",
                        help=help_text,
                        type="primary" if active else "secondary",
                    )
                    conv_del_col.button("", icon=":material/delete:", key=f"del_conv_{conversation['id']}",
                                        help="Supprimer cette discussion", width="stretch",
                                        on_click=ask_delete, args=(f"conv:{conversation['id']}",))
                    confirm_box(f"conv:{conversation['id']}", f"conv_{conversation['id']}",
                                "**Supprimer cette discussion ?** Elle sera effacée définitivement.",
                                delete_conversation, (conversation["id"],))
            else:
                st.caption("Aucune discussion pour le moment.")
            if mongo_collection() is None:
                st.caption("⚠️ MongoDB n’est pas configuré : les discussions ne sont pas sauvegardées.")
        with st.container(key="panel_courses"):
            st.markdown(f'<div class="panel-title">{icon("book", 20, "var(--blue)")} Mes cours</div>',
                        unsafe_allow_html=True)
            keys = [c["key"] for c in st.session_state.courses]
            if keys:
                labels = {c["key"]: f"{c['name']} · {c['loaded']:%d/%m}" for c in st.session_state.courses}
                # Une liste par discussion : une nouvelle discussion commence sans cours coché.
                pick_key = f"course_pick_{st.session_state.active_conversation_id}"
                extra = {}
                if st.session_state.course_key in keys:
                    st.session_state[pick_key] = st.session_state.course_key
                else:
                    st.session_state.pop(pick_key, None)
                    extra["index"] = None
                with st.container(key="course_pick"):
                    st.radio("Cours actif", keys, key=pick_key, on_change=on_pick_course, args=(pick_key,),
                             format_func=lambda k: labels.get(k, "Cours"), label_visibility="collapsed", **extra)
            else:
                st.caption("Aucun cours chargé. Utilise le bouton ＋ dans la discussion.")
        with st.container(key="panel_tips"):
            st.markdown(
                f"""<div class="panel-title">💡 Astuces</div>
                <div class="tip">{icon('check', 17, 'var(--green)')} Le bouton ＋ de la zone de message joint un PDF</div>
                <div class="tip">{icon('check', 17, 'var(--green)')} Clique sur un cours pour le rendre actif</div>
                <div class="tip">{icon('check', 17, 'var(--green)')} Résumés et quiz sont gardés dans la Bibliothèque</div>""",
                unsafe_allow_html=True,
            )

# =========================================================
# Mes cours
# =========================================================
elif page == "Mes cours":
    show_hero("Mes cours", "Tes supports de révision", "clique sur un cours pour le reprendre")
    head_col, refresh_col = st.columns([6, 1.4], vertical_alignment="bottom")
    with head_col:
        section(f"📚 Mes cours enregistrés ({len(st.session_state.courses)})")
    with refresh_col:
        st.button("Actualiser", icon=":material/refresh:", key="refresh_courses",
                  on_click=refresh_resources, width="stretch")
    if st.session_state.courses:
        for i, c in enumerate(st.session_state.courses):
            tile_col, del_col = st.columns([16, 1], gap="small", vertical_alignment="center")
            with tile_col:
                course_tile(c, f"list{i}")
            with del_col:
                st.button("", icon=":material/delete:", key=f"del_course_{i}", help="Supprimer ce cours",
                          on_click=ask_delete, args=(f"course:{c['key']}",), width="stretch")
            confirm_box(f"course:{c['key']}", f"course_{i}",
                        f"**Supprimer le cours « {esc(c['name'])} » ?** Son PDF, ses passages, ses résumés "
                        "et ses quiz seront effacés définitivement. Tes discussions sont conservées.",
                        delete_course, (c["key"],))
    else:
        st.markdown('<div class="empty">Aucun cours n’a encore été chargé.</div>', unsafe_allow_html=True)
        st.button("Importer un PDF dans l’Assistant IA", icon=":material/upload_file:", type="primary",
                  on_click=go, args=("Assistant IA",))

# =========================================================
# Progression
# =========================================================
elif page == "Progression":
    show_hero("Progression", "Ton apprentissage", "tes scores aux quiz et ton objectif de la semaine")
    if not render_quiz_player("Progression"):
        attempts = st.session_state.attempts
        week_ago = datetime.now() - timedelta(days=7)
        avg = sum(a["pct"] for a in attempts) / len(attempts) if attempts else None
        best = max((a["pct"] for a in attempts), default=None)
        week = sum(1 for a in attempts if a["ts"] >= week_ago)
        kpis = [
            ("trophy", "var(--gold)", str(len(attempts)), "Quiz passés"),
            ("chart", "var(--blue)", f"{avg:.0f}%" if avg is not None else "—", "Score moyen"),
            ("check", "var(--green)", f"{best:.0f}%" if best is not None else "—", "Meilleur score"),
            ("clock", "var(--purple)", str(week), "Quiz cette semaine"),
        ]
        st.markdown('<div class="kpis">' + "".join(
            f'<div class="kpi"><div class="kpi-ic">{icon(ic, 20, col)}</div><div class="kpi-v">{v}</div>'
            f'<div class="kpi-l">{l}</div></div>' for ic, col, v, l in kpis) + '</div>', unsafe_allow_html=True)

        # Passer un quiz
        section("🧠 Passer un quiz")
        choices = quiz_choices()
        if choices:
            with st.container(key="panel_start_quiz"):
                pick_col, go_col = st.columns([4, 1.3], vertical_alignment="bottom")
                labels = {library_key(x): f"{x['course']} · {x['ts']:%d/%m %H:%M} · {len(x['questions'])} question{'s' if len(x['questions']) > 1 else ''}"
                          for x in choices}
                chosen = pick_col.selectbox("Quiz", list(labels), format_func=labels.get, key="progress_quiz_pick")
                go_col.button("Commencer", icon=":material/play_arrow:", type="primary", width="stretch",
                              key="progress_start_quiz", on_click=start_quiz, args=(chosen, "Progression"))
        else:
            st.markdown('<div class="empty">Aucun quiz pour l’instant. Génère-en un dans l’Assistant IA '
                        '(bouton <b>Quiz</b>), puis reviens ici pour le passer.</div>', unsafe_allow_html=True)

        left, right = st.columns([1, 1.7], gap="medium")
        with left:
            progress_panel()
        with right:
            with st.container(key="panel_scores"):
                st.markdown(f'<div class="panel-title">{icon("chart", 20, "var(--blue)")} Évolution de mes scores</div>',
                            unsafe_allow_html=True)
                if len(attempts) >= 2:
                    import altair as alt
                    import pandas as pd
                    df = pd.DataFrame({"Date": [a["ts"] for a in attempts], "Score": [a["pct"] for a in attempts],
                                       "Cours": [a["course"] for a in attempts]}).sort_values("Date")
                    base = alt.Chart(df).encode(
                        x=alt.X("Date:T", axis=alt.Axis(format="%d/%m", title=None, labelColor="#64748B", grid=False,
                                                        tickCount={"interval": "day", "step": 1})),
                        y=alt.Y("Score:Q", scale=alt.Scale(domain=[0, 100]),
                                axis=alt.Axis(title="Score (%)", labelColor="#64748B", titleColor="#64748B")),
                        tooltip=[alt.Tooltip("Date:T", format="%d/%m %H:%M"), "Cours:N",
                                 alt.Tooltip("Score:Q", format=".0f", title="Score (%)")])
                    chart = (base.mark_line(color="#2563EB", strokeWidth=2.5)
                             + base.mark_circle(color="#2563EB", size=70))
                    st.altair_chart(chart.properties(height=230), width="stretch")
                elif attempts:
                    st.caption("Passe au moins deux quiz pour voir ton évolution.")
                else:
                    st.caption("Ton évolution apparaîtra après ton premier quiz.")

        # Moyenne par cours
        if attempts:
            section("📊 Score moyen par cours")
            by_course = {}
            for a in attempts:
                by_course.setdefault(a["course"], []).append(a["pct"])
            rows = sorted(((c, sum(v) / len(v), len(v)) for c, v in by_course.items()), key=lambda r: -r[1])
            with st.container(key="panel_by_course"):
                st.markdown("".join(
                    f'<div class="bar-row"><div class="bar-name">{esc(c)}</div>'
                    f'<div class="bar-track"><span style="width:{m:.0f}%" class="tone-{score_label(m)[1]}-bar"></span></div>'
                    f'<div class="bar-val">{m:.0f}% <small>({n})</small></div></div>' for c, m, n in rows),
                    unsafe_allow_html=True)

            section("🕘 Dernières tentatives")
            with st.container(key="panel_attempts"):
                for i, a in enumerate(attempts[:10]):
                    tone = score_label(a["pct"])[1]
                    info_col, btn_col = st.columns([6, 1.3], vertical_alignment="center")
                    info_col.markdown(
                        f'<div class="att"><span class="att-score tone-{tone}">{a["pct"]:.0f}%</span>'
                        f'<div><div class="t">{esc(a["course"])}</div><div class="s">{ago(a["ts"])}</div></div></div>',
                        unsafe_allow_html=True)
                    item = next((x for x in choices if x.get("db_id") == a["quiz_id"]), None)
                    if item:
                        btn_col.button("Repasser", icon=":material/replay:", key=f"redo_{i}", width="stretch",
                                       on_click=start_quiz, args=(library_key(item), "Progression"))

        with st.expander("Mes autres activités (questions, résumés, quiz générés)"):
            activity_panel(limit=15)

# =========================================================
# Bibliothèque
# =========================================================
elif page == "Bibliothèque":
    show_hero("Bibliothèque", "Tes ressources", "résumés et quiz enregistrés")
    if render_quiz_player("Bibliothèque"):
        pass
    elif st.session_state.library:
        section("📖 Mes ressources")
        for i, item in enumerate(st.session_state.library):
            key = library_key(item)
            item_col, del_col = st.columns([16, 1], gap="small", vertical_alignment="top")
            with del_col:
                st.button("", icon=":material/delete:", key=f"del_lib_{i}", help="Supprimer",
                          on_click=ask_delete, args=(f"lib:{key}",), width="stretch")
            confirm_box(f"lib:{key}", f"lib_{i}",
                        f"**Supprimer ce {item['type'].lower()} « {esc(item['course'])} » ?** "
                        + ("Il sera effacé définitivement, avec tes résultats à ce quiz."
                           if item["type"] == "Quiz" else "Il sera effacé définitivement de ta Bibliothèque."),
                        confirm_delete, (key,))
            with item_col, st.expander(f"{'📄' if item['type'] == 'Résumé' else '🧠'} {item['type']} · {item['course']} · {ago(item['ts'])}"):
                if item["type"] == "Quiz" and item.get("questions"):
                    st.button("Passer ce quiz", icon=":material/play_arrow:", type="primary", key=f"take_{i}",
                              on_click=start_quiz, args=(key, "Bibliothèque"))
                    # Questions sans les réponses ; corrigé seulement à la demande
                    st.markdown("\n\n".join(
                        f"**{n}. {q['text']}**\n\n" + "\n".join(f"- {l}) {o}" for l, o in zip("ABCD", q["options"]))
                        for n, q in enumerate(item["questions"], start=1)))
                    if st.toggle("Afficher les réponses", key=f"show_answers_{i}"):
                        st.markdown(item["content"])
                else:
                    st.markdown(item["content"])
                if not item.get("db_id"):
                    st.caption("⚠️ Pas encore enregistré dans Supabase (visible seulement pendant cette session).")
                    st.button("Réessayer l’enregistrement", icon=":material/cloud_upload:", key=f"retry_{i}",
                              on_click=retry_save, args=(key,))
                safe_course = re.sub(r"[^A-Za-z0-9_-]+", "_", str(item["course"])).strip("_") or "cours"
                st.download_button("Télécharger (.md)", item["content"], key=f"dl_{i}",
                                   file_name=f"{'resume' if item['type'] == 'Résumé' else 'quiz'}_{safe_course}.md",
                                   icon=":material/download:")
    else:
        section("📖 Mes ressources")
        st.markdown('<div class="empty">Les résumés et quiz que tu génères apparaîtront ici.</div>', unsafe_allow_html=True)

# =========================================================
# Analyse Data Science (page indépendante)
# =========================================================
elif page == "Analyse Data Science":
    render_data_science_page()

if page != "Assistant IA":
    st.markdown('<div class="footer">StudentAI · Learn • Ask • Grow</div>', unsafe_allow_html=True)