"""Build GitHub Pages HTML from reviewed local content; no runtime translation service."""
from pathlib import Path
from html import escape as esc
import json
ROOT=Path(__file__).resolve().parents[1]
LOCALES=('en','zh-Hant','zh-Hans','ja','ko','de','fr','es','hi')
CV='https://drive.google.com/file/d/1OAQTz8U2K9yv7TomwkzeROwLyrXAwVQ4/view?usp=drive_link'
BASE='https://ashut90.github.io/ashutoshtiwari.github.io/'
UI=json.loads((ROOT/'content/ui.json').read_text())
SKILLS=json.loads((ROOT/'content/skills.json').read_text())
PROJECTS=json.loads((ROOT/'content/projects.json').read_text())
CHAT=json.loads((ROOT/'content/chat.json').read_text())
PAGES=('index','about','skills','projects','resume','contact','admin')
SKILL_MAP={s['id']:s for s in SKILLS}
PROJECT_MAP={p['id']:p for p in PROJECTS}

def validate():
    for key,values in UI.items():
        assert set(values)==set(LOCALES), f'Missing locale: {key}'
        assert all(values.values()), f'Empty translation: {key}'
    assert len(SKILLS)==28
    assert len(SKILL_MAP)==len(SKILLS)
    for s in SKILLS:
        assert set(s['description'])==set(LOCALES) and all(s['description'].values())
        assert all(x in SKILL_MAP for x in s['related'])
        assert all(x in PROJECT_MAP for x in s['projects'])
    for p in PROJECTS:
        for field in ('name','problem','architecture'): assert set(p[field])==set(LOCALES) and all(p[field].values())
        assert all(x in SKILL_MAP for x in p['skills'])


def build(lang,page):
    prefix='' if lang=='en' else '../../'
    t=lambda key:esc(UI[key][lang])
    loc=lambda value:esc(value[lang])
    key='home' if page=='index' else page
    def link(page,key=None):return f'<a href="{page}.html">{t(key or page)}</a>'
    def title(k,cmd=''):
        return f'<header class="page-heading"><p class="eyebrow">{esc(cmd)}</p><h1>{t(k)}</h1></header>'
    def tags(ids):return ''.join(f'<a class="skill-tag-pill" href="skills.html#{i}">{esc(SKILL_MAP[i]["name"])}</a>' for i in ids)
    def timeline():
        companies=['Elytone Electronics','Truetel Taiwan','CIeNET Technologies','Tamkang University']
        dates=['2024-06 — 2026-05','2021-09 — 2023-05','2020-11 — 2021-09','2018-07 — 2020-11']
        return '<div class="timeline">'+''.join(f'<article class="tl-entry"><p class="tl-date">{dates[i]}</p><h3>{co}</h3><p class="accent">{t("role"+str(i+1))}</p><p>{t("work"+str(i+1))}</p></article>' for i,co in enumerate(companies))+'</div>'
    nav=''.join(f'<a href="{p}.html"'+(' aria-current="page"' if p==page else '')+f'>{t("home" if p=="index" else p)}</a>' for p in PAGES if p!='admin')
    nav=nav.replace('<a href="projects.html"', f'<a href="about.html#experience">{t("experienceNav")}</a><a href="projects.html"')
    options=''.join(f'<option value="{code}"'+(' selected' if code==lang else '')+f'>{name}</option>' for code,name in [('en','English'),('zh-Hant','繁體中文'),('zh-Hans','简体中文'),('ja','日本語'),('ko','한국어'),('de','Deutsch'),('fr','Français'),('es','Español'),('hi','हिन्दी')])
    person=json.dumps({'@context':'https://schema.org','@type':'Person','name':'Ashutosh Tiwari','jobTitle':UI['headline'][lang],'url':BASE,'sameAs':['https://github.com/Ashut90','https://www.linkedin.com/in/ashutosh-tiwari94/']},ensure_ascii=False).replace('<','\\u003c')
    head=f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t(key)} · Ashutosh Tiwari</title><meta name="description" content="{t('headline')} — {t('tagline')}">
<link rel="canonical" href="{BASE+('' if lang=='en' else 'locales/'+lang+'/')+page+'.html'}">
<meta property="og:title" content="{t(key)} · Ashutosh Tiwari"><meta property="og:description" content="{t('tagline')}"><meta property="og:type" content="website"><meta name="twitter:card" content="summary"><link rel="icon" href="{prefix}images/favicon.svg" type="image/svg+xml"><script type="application/ld+json">{person}</script>
'''+''.join(f'<link rel="alternate" hreflang="{l}" href="{BASE+("" if l=="en" else "locales/"+l+"/")+page+".html"}">\n' for l in LOCALES)+f'''<link rel="alternate" hreflang="x-default" href="{BASE+page+'.html'}">
<link rel="stylesheet" href="{prefix}css/style.css">{(f'<link rel="stylesheet" href="{prefix}css/{"home" if page=="index" else page}.css">' if page in ['index','about','skills','resume'] else '')}<link rel="stylesheet" href="{prefix}css/v2.css">
{('<meta name="robots" content="noindex">' if page=='admin' else '')}</head>
<body data-page="{page}" data-root="{prefix}"><a class="skip-link" href="#main">{t('skip')}</a>
<canvas id="matrix-canvas" aria-hidden="true"></canvas>
<header class="v2-header"><a class="brand" href="index.html"><span class="brand-chip">AT</span><span>Ashutosh Tiwari<small>{t('headline')}</small></span></a>
<div class="header-tools"><label for="language">{t('language')}</label><select id="language">{options}</select><button type="button" id="motion-toggle" aria-pressed="false" data-on="{t('motion')}" data-off="{t('motionOn')}">{t('motion')}</button></div>
<a class="button header-cv" href="{CV}" target="_blank" rel="noopener">{t('viewCV')}</a><button type="button" id="menu-toggle" aria-expanded="false" aria-controls="primary-nav">{t('menu')}</button><nav id="primary-nav" aria-label="{t('explore')}">{nav}</nav></header><main id="main" tabindex="-1">'''
    body=''
    if page=='index':
        body=f'''<svg id="connectors" aria-hidden="true"></svg><section class="hero-section hero-grid"><div class="hero"><p class="eyebrow">{t('headline')}</p><h1 class="personal-name">Ashutosh<br>Tiwari</h1><p class="hero-role">{t('headline')}</p><p class="role">{t('tagline')}</p><p class="lead">{t('intro')}</p><p class="open-to">{t('location')}</p><div class="actions"><a class="primary" href="projects.html">{t('viewWork')}</a><a class="button" href="{CV}" target="_blank" rel="noopener">{t('viewCV')}</a><a class="button" href="contact.html">{t('contactMe')}</a></div></div>
<div class="processor" id="monitor-anchor" aria-hidden="true"><img class="processor-art" src="{prefix}images/processor-pixel.svg" width="320" height="320" alt=""></div></section>
<section class="portal-grid-section"><h2>{t('expertise')}</h2><div class="cards-grid">'''
        for cat,ids in [('kernel',['yocto','kernel','drivers']),('hardware',['soc','usb','jtag']),('software',['python','c','web'])]:
            body+=f'<article class="term-card"><h3>{t(cat)}</h3><div class="tag-list">{tags(ids)}</div></article>'
        body+='</div></section>'
        body+=f'<section><h2>{t("experienceNav")}</h2><div class="experience-preview">'
        for i,co in enumerate(['Elytone Electronics','Truetel Taiwan','CIeNET Technologies']):
            body+=f'<article class="profile-card"><h3>{co}</h3><p>{t("role"+str(i+1))}</p><a href="about.html#experience">{t("experienceNav")}</a></article>'
        body+='</div></section>'
        body+=f'<section><h2>{t("contributions")}</h2><div class="contribution-list"><p>{t("wifiWork")}</p><p>{t("bspWork")}</p><p>{t("work2")}</p></div></section>'
        body+=f'<section><h2>{t("selected")}</h2><div class="featured-grid">'
        for pid in ['eaedk','wifi','pdf-tutor']:
            pr=PROJECT_MAP[pid]
            body+=f'<article class="profile-card"><h3>{loc(pr["name"])}</h3><p>{esc(pr["stack"])}</p><p>{loc(pr["problem"])}</p><a href="projects.html#{pid}">{t("view")}</a></article>'
        body+=f'</div></section><section class="recruiter-contact"><h2>{t("contactMe")}</h2><p>{t("contactIntro")}</p><div class="actions"><a class="primary" href="{CV}" target="_blank" rel="noopener">{t("viewCV")}</a><a class="button" href="mailto:ash945512@gmail.com">ash945512@gmail.com</a><a href="contact.html">{t("contactOptions")}</a></div></section>'
    elif page=='about':
        body=title('about','$ whoami')+f'<div class="about-cols visible"><div class="about-left"><section class="asec visible"><h2>{t("headline")}</h2><p class="lead">{t("aboutIntro")}</p></section><section class="asec visible"><h2>{t("approach")}</h2><p>{t("method")}</p></section><section class="asec visible"><h2>{t("education")}</h2><p>{t("degree1")}</p><p>{t("degree2")}</p></section></div><section class="about-right" id="experience"><h2>{t("career")}</h2>{timeline()}</section></div>'
    elif page=='skills':
        body=title('skills','$ lsmod --explore')+f'<p class="lead">{t("skillHelp")}</p><div class="skill-filters"><label>{t("search")}<input type="search" id="skill-search"></label><label>{t("category")}<select id="skill-category"><option value="all">{t("all")}</option>'+''.join(f'<option value="{c}">{t(c)}</option>' for c in ['kernel','hardware','software','validation','ai'])+f'</select></label></div><p id="skill-count" aria-live="polite"></p><p id="skill-empty" hidden>{t("noResults")}</p><svg id="pcb-traces" aria-hidden="true"></svg><div class="skills-map">'
        for s in SKILLS:
            rel=' '.join(s['related'])
            evidence='' if s['applied'] else t('notClaimed')
            if s['applied']:
                if s['id'] == 'web': evidence=t('webWork')
                elif s['id'] in ['sqlite','llm']:
                    evidence=loc(PROJECT_MAP['eaedk']['architecture'])
                elif s['id']=='cpp': evidence=t('work4')
                elif s['id'] in ['python','shell','android','validation']: evidence=t('work2')
                elif s['id']=='audio': evidence=loc(PROJECT_MAP['audio']['architecture'])
                elif s['id'] in ['arm','dma','c']: evidence=t('firmwareWork')
                elif s['id'] in ['yocto','kernel','devicetree']: evidence=t('bspWork')
                elif s['id'] in ['wifi','drivers','usb']: evidence=t('wifiWork')
                else: evidence=t('work1')
            refs=''.join(f'<a href="projects.html#{pid}">{loc(PROJECT_MAP[pid]["name"])}</a>' for pid in s['projects'])
            body+=f'''<details class="skill-node" id="{s['id']}" data-category="{s['category']}" data-related="{rel}"><summary class="skill-chip">{esc(s['name'])}<span>{t(s['category'])}</span></summary><div class="skill-description"><h3>{t('experience')}</h3><p class="classification">{t('applied' if s['applied'] else 'unconfirmed')}</p><p>{evidence}</p><h3>{t('purpose')}</h3><p>{loc(s['description'])}</p><a href="resume.html">{t('evidence')}</a><h3>{t('tools')}</h3><p>{esc(s['tools'])}</p><h3>{t('related')}</h3><div class="tag-list">{''.join(f'<a href="#{r}">{esc(SKILL_MAP[r]["name"])}</a>' for r in s['related'])}</div>{(f'<h3>{t("relatedProjects")}</h3><div class="tag-list">{refs}</div>' if refs else "")}</div></details>'''
        body+='</div>'
    elif page=='projects':
        body=title('projects','$ projects')+f'<p class="lead">{t("selected")}</p><div class="project-index">'+''.join(f'<a href="#{p["id"]}">{loc(p["name"])}</a>' for p in PROJECTS)+f'</div><label class="project-filter">{t("category")}<select id="project-category"><option value="all">{t("all")}</option><option value="embedded">{t("embedded")}</option><option value="software">{t("openSource")}</option></select></label><div class="case-studies">'
        for p in PROJECTS:
            body+=f'<article class="case-study" data-category="{'software' if p['repo'] else 'embedded'}" id="{p["id"]}"><p class="eyebrow">{esc(p["stack"])}</p><h2>{loc(p["name"])}</h2><h3>{t("problem")}</h3><p>{loc(p["problem"])}</p><details><summary>{t("details")}</summary><h3>{t("contribution")}</h3><p>{loc(p["architecture"])}</p></details><div class="tag-list">{tags(p["skills"])}</div>'
            if p['repo']:
                body+=f'<div class="repo-links"><a href="https://github.com/Ashut90/{p["repo"]}" target="_blank" rel="noopener">{t("source")}</a><button type="button" class="repo-load" data-repo="{p["repo"]}" data-loading="{t("loading")}" data-error="{t("offline")}" data-updated="{t("updated")}">{t("githubLoad")}</button><p class="repo-result" aria-live="polite"></p></div>'
            body+='</article>'
        body+=f'</div><p class="muted">{t("githubHelp")}</p>'
    elif page=='resume':
        body=title('resume','$ cat cv.txt')+f'<p class="lead">Ashutosh Tiwari · {t("headline")}</p><p>{t("tagline")}</p><p><a href="mailto:ash945512@gmail.com">ash945512@gmail.com</a> · <a href="https://github.com/Ashut90">github.com/Ashut90</a></p><div class="actions no-print"><button type="button" id="print-resume">{t("print")}</button><a class="button" href="https://drive.google.com/uc?export=download&amp;id=1OAQTz8U2K9yv7TomwkzeROwLyrXAwVQ4" target="_blank" rel="noopener">{t("download")}</a></div><div class="resume-cols"><section class="resume-left"><h2>{t("career")}</h2>{timeline()}</section><aside class="resume-right"><h2>{t("education")}</h2><p>{t("degree1")}</p><p>{t("degree2")}</p><h2>{t("skills")}</h2><div class="tag-list">{tags(["yocto","kernel","drivers","python","jtag","audio"])}</div></aside></div>'
        body+=f'<section class="cv-viewer no-print"><h2>{t("cvPreview")}</h2><p>{t("cvFallback")}</p><div class="actions"><button type="button" id="load-cv" data-title="{t("cvPreview")}">{t("loadCV")}</button><a href="{CV}" target="_blank" rel="noopener">{t("viewCV")}</a></div><div id="cv-frame"></div></section>'
    elif page=='contact':
        body=title('contactTitle','$ contact --email')+f'<p class="lead">{t("contactIntro")}</p><p>{t("location")}</p><div class="contact-grid"><section class="contact-card"><h2>{t("contactOptions")}</h2><p><a href="mailto:ash945512@gmail.com">ash945512@gmail.com</a></p><p><a href="https://www.linkedin.com/in/ashutosh-tiwari94/" target="_blank" rel="noopener">LinkedIn</a></p><p><a href="https://github.com/Ashut90" target="_blank" rel="noopener">GitHub</a></p><p class="notice">{t("chatDisabled")}</p></section><form id="contact-form" class="contact-card"><label for="message">{t("message")}</label><textarea id="message" rows="7" required maxlength="2000" aria-describedby="mail-note"></textarea><button type="submit">{t("email")}</button><p id="mail-note">{t("mailNote")}</p></form></div>'
    else: body=title('admin')+f'<p>{t("chatDisabled")}</p><a href="mailto:ash945512@gmail.com">{t("email")}</a>'
    scripts=['matrix','site','chat-config','chat']
    if page=='index':scripts+=['connectors']
    if page in ['skills','projects','contact']:scripts+=[page]
    chat=f'''<button type="button" id="chat-launch" class="chat-launch" aria-expanded="false" aria-controls="chat-panel">{t('chat')}</button><section id="chat-panel" class="chat-panel" aria-label="{t('chat')}" hidden data-ready="{t('ready')}" data-error="{t('chatError')}" data-sending="{t('sending')}" data-sent="{t('sent')}"><div class="chat-heading"><h2>{t('chat')}</h2><button type="button" id="chat-close" aria-label="{t('close')}">×</button></div><p id="chat-status" role="status">{t('chatDisabled')}</p><p><a href="mailto:ash945512@gmail.com">{t('email')}</a></p><div id="chat-messages" role="log" aria-live="polite"></div><form id="chat-form" hidden><label for="chat-name">{t('name')}</label><input type="text" id="chat-name" maxlength="80" autocomplete="name" required><label for="chat-email">{t('optionalEmail')}</label><input type="email" id="chat-email" maxlength="254" autocomplete="email"><label for="chat-message">{t('message')}</label><textarea id="chat-message" rows="3" maxlength="2000" required></textarea><p class="chat-privacy">{t('chatPrivacy')}</p><button type="submit" id="chat-send">{t('send')}</button><button type="button" id="chat-delete">{t('deleteChat')}</button></form><button type="button" id="chat-retry" hidden>{t('retry')}</button></section>'''
    foot=f'</main>{chat}<footer class="v2-footer"><span>© Ashutosh Tiwari</span><span>{t("footer")}</span><a href="contact.html">{t("contact")}</a></footer>'+''.join(f'<script src="{prefix}js/{s}.js"></script>' for s in scripts)+'</body></html>\n'
    return (head+body+foot).replace('><', '>\n<')

validate()
if CHAT.get('enabled') and not CHAT.get('endpoint','').startswith('https://'): raise ValueError('Enabled chat requires an HTTPS endpoint')
(ROOT/'js/chat-config.js').write_text('window.PORTFOLIO_CHAT = '+json.dumps(CHAT)+';\n')
for lang in LOCALES:
    dest=ROOT if lang=='en' else ROOT/'locales'/lang
    dest.mkdir(parents=True,exist_ok=True)
    for page in PAGES:(dest/(page+'.html')).write_text(build(lang,page))
urls=[BASE+('' if l=='en' else 'locales/'+l+'/')+p+'.html' for l in LOCALES for p in PAGES if p!='admin']
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in urls)+'</urlset>\n')
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /ashutoshtiwari.github.io/admin.html\nSitemap: '+BASE+'sitemap.xml\n')
print(f'Built {len(PAGES)*len(LOCALES)} static pages; {len(SKILLS)} skills; {len(PROJECTS)} project studies; all locale fields validated')
