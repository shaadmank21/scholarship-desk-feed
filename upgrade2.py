"""One-time upgrade, part 2: page, settings and daily robot. Deleted after it runs."""
import json,pathlib,re
R=pathlib.Path(__file__).resolve().parent
# ---- page
t=R/'site/desk_template.html'; s=t.read_text(encoding='utf-8')
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
r('Fully funded MS, 2027','Fully funded MS and PhD')
r('f:{mode:"eligible",q:""','f:{deg:"all",mode:"eligible",q:""')
r('auto:true,hours:6','auto:true,hours:1')
r('/* ---------- your rules ---------- */','''const isPhd=d=>d.degree==="PhD",hasPhd=d=>d.degree==="PhD"||d.degree==="Both",isProf=d=>!!d.prof;
const WANT=[["all","Both"],["ms","Master's"],["phd","PhD"]],wants=(d,w)=>w==="ms"?!isPhd(d):w==="phd"?hasPhd(d):true;
const covState=x=>{x=String(x||"");return !x||x==="—"||/not stated|check|confirm|varies|rarely|reported|ask the/i.test(x)?"ask":/^(usually )?not covered|paid by you/i.test(x)?"no":/from (the )?(monthly |living )?(stipend|salary|allowance|package)|paid from|included in the [^ ]* ?allowance/i.test(x)?"self":"yes"};
const coversAll=d=>covState((d.funding||{}).travel)==="yes"&&covState((d.funding||{}).tuition)==="yes";
const DEGS=[["all","Everything"],["prof","Professor-funded"],["cover","Travel covered too"],["soon","Closing in 14 days"],["auto","New finds"]];
const degOk=(d,k)=>k==="ms"?!isPhd(d):k==="phd"?hasPhd(d):k==="prof"?isProf(d):k==="cover"?coversAll(d):k==="soon"?(left(d)!=null&&left(d)>=0&&left(d)<=14):k==="auto"?!!d.auto||isFresh(d):true;
const degTags=d=>`<span class="badge deg ${hasPhd(d)?"phd":""}">${isPhd(d)?"PhD":hasPhd(d)?"Master's or PhD":"Master's"}</span>${isProf(d)?' <span class="badge deg">Professor-funded</span>':""}`;
/* ---------- your rules ---------- */''')
r('l:"Allows a second master\'s"','l:hasPhd(d)?"Accepts your master\'s degree":"Allows a second master\'s"')
r('<div class="body"><h3>${esc(d.short)}','<div class="body"><h3>${esc(d.short.replace(/^PhD · /,""))} ${degTags(d)}')
r('.badge.new{','.badge.deg{font-weight:600;vertical-align:2px}.badge.phd{background:var(--fieldSoft);color:var(--field)}.badge.new{')
r('if(f.mode==="full"&&mm.tier!==1)return false;','if(!degOk(d,f.deg||"all"))return false;\n  if(f.mode==="full"&&mm.tier!==1)return false;')
r('const cnt=m=>ALL.filter(d=>open(d)&&(','const dg=f.deg||"all",cnt=m=>ALL.filter(d=>open(d)&&degOk(d,dg)&&(')
r('<i>${ALL.filter(d=>open(d)&&(r==="All"','<i>${ALL.filter(d=>open(d)&&degOk(d,dg)&&(r==="All"')
r('`<div class="bar"><div class="seg" role="tablist">${[["eligible"','`<div class="bar"><div class="seg degseg" role="group" aria-label="Degree and funding">${DEGS.map(([k,l])=>`<button class="${dg===k?"on":""}" aria-pressed="${dg===k}" data-deg="${k}">${l} <span class="num">${ALL.filter(d=>open(d)&&degOk(d,k)).length}</span></button>`).join("")}</div></div>\n <div class="bar"><div class="seg" role="tablist">${[["eligible"')
r('ALL.filter(d=>(f.region==="All"||d.region===f.region)&&match(d).tier===2','ALL.filter(d=>degOk(d,f.deg||"all")&&(f.region==="All"||d.region===f.region)&&match(d).tier===2')
r('[data-act],[data-mode]','[data-act],[data-deg],[data-mode]')
r(' if(d.mode){S.f.mode=d.mode;',' if(d.deg){S.f.deg=d.deg;S.f.sort=d.deg==="soon"?"deadline":"match";if(S.page!=="explore"){S.f={...fresh().f,deg:d.deg,sort:S.f.sort};S.page="explore";scrollTo(0,0)}save();render();return}\n if(d.mode){S.f.mode=d.mode;')
r('if(d.month!=null&&t.classList.contains("mo")){S.f.month=d.month;','if(d.month!=null&&t.classList.contains("mo")){S.f.deg="all";S.f.month=d.month;')
r('<h2>Best matches for your profile <small>fully eligible, highest profile match first</small></h2>','${phdHome()}<h2>Best matches for your profile <small>fully eligible, highest profile match first</small></h2>')
r('function newForYou(){','''function phdHome(){if(S.want==="phd")return"";const L=ALL.filter(d=>hasPhd(d)&&match(d).tier<3&&(left(d)==null||left(d)>=0)),P=ALL.filter(d=>isProf(d)&&(left(d)==null||left(d)>=0)).length;if(!L.length)return"";
 const top=L.slice().sort((a,b)=>pm(b).total-pm(a).total).slice(0,4).sort((a,b)=>(left(a)??999)-(left(b)??999));
 return `<h2>PhD positions for you <small>best matches, closing soonest first</small></h2>${top.map(d=>ticket(d)).join("")}<div class="row" style="margin:12px 0 26px"><button class="btn go" data-want="phd" data-go="1">All ${L.length} PhD positions</button><button class="btn" data-deg="prof">${P} professor-funded</button></div>`}
function newForYou(){''')
r('Every morning at 8:00 Dhaka time your GitHub repository checks','Every 3 hours your GitHub repository checks')
r("new fully funded master's that fit your profile","new fully funded master's and PhD positions that fit your profile")
r('c=["Name","Country"','c=["Name","Degree","Professor-funded","Country"'); r('return [d.name,d.country,','return [d.name,isPhd(d)?"PhD":hasPhd(d)?"Master\'s or PhD":"Master\'s",isProf(d)?"Yes":"No",d.country,')
r('<div class="meta">${esc(d.hosts||"")}</div></div>\n','<div class="meta">${esc(d.hosts||"")}</div><div style="margin-top:8px">${degTags(d)}</div></div>\n')
r("Why a second master's: my first MS gave me lab-scale results. ${d.short} adds what I am missing: ${fields} at international scale, in research groups and industry settings that do not exist in Bangladesh yet. It is a continuation of the same question with new tools, not a repetition.",
 "${isPhd(d)?`Why a PhD now: my MS gave me lab-scale results and a clear question. This position would let me study it in depth, in ${fields}, with your group's methods and equipment.`:`Why a second master's: my first MS gave me lab-scale results. ${d.short} adds what I am missing: ${fields} at international scale, in research groups and industry settings that do not exist in Bangladesh yet. It is a continuation of the same question with new tools, not a repetition.`}")
r('Subject: Prospective MS student','Subject: Prospective [MS / PhD] student')
r("Would you consider a master's student in your group","Do you have a funded place for [a master's / a PhD] student in your group")
r("[GKS / MEXT / UST / your university's funded MS]","[GKS / MEXT / UST / your university's funded MS or PhD]")
r('if(!S.init){migrate()','if(S.ver2!==1){S.feed.hours=1;S.ver2=1;save()}if(!S.init){migrate()')
r('+hero+\n','+hero+quick()+\n')
r('function vHome(){',"""function quick(){const op=d=>left(d)==null||left(d)>=0,n=k=>ALL.filter(d=>op(d)&&degOk(d,k)).length;
 return `<div class="quick">${[["prof","Funded by a professor"],["cover","Tuition, living and travel covered"],["soon","Closing in 14 days"],["auto","New finds"]].map(([k,l])=>`<button data-deg="${k}"><b class="num">${n(k)}</b><span>${l}</span></button>`).join("")}</div>`}
function vHome(){""")
r('.badge.deg{','.quick{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:0 0 26px}.quick button{border:1px solid var(--line);background:var(--surface);border-radius:14px;padding:14px 16px;text-align:left}.quick button:hover{border-color:var(--field)}.quick b{display:block;font:700 26px/1.1 var(--display);color:var(--field)}.quick span{font-size:13.5px;font-weight:600}.degseg{max-width:100%;overflow-x:auto}.degseg button{white-space:nowrap}.more{margin-bottom:12px}.more summary{margin-bottom:10px}@media (max-width:860px){.quick{grid-template-columns:1fr 1fr}.quick button{padding:12px}.want{flex-wrap:wrap}.want span{width:100%}.want button{flex:1;padding:12px 6px}}.badge.deg{')
r('<div class="bar"><div class="chips">${regs}</div></div>','<details class="more" ${(f.more??innerWidth>860)||f.region!=="All"||f.field!=="All"||f.month!=="All"?"open":""}><summary>More filters: country, field, deadline</summary><div class="bar"><div class="chips">${regs}</div></div>')
r('data-act="csv">Download list</button></div>','data-act="csv">Download list</button></div></details>')
r('function closeModalSilently()','document.addEventListener("toggle",e=>{if(e.target.classList&&e.target.classList.contains("more")){S.f.more=e.target.open;save()}},true);\nfunction closeModalSilently()')
r('.quick{display:grid','.sect{margin:0;padding-left:20px}.sect li{margin:9px 0}.sect b{display:block}.pills{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.pills span{background:var(--soft);border-radius:99px;padding:4px 11px;font-size:13px}.quick{display:grid')
r('margin:0 0 26px}.quick button','margin:14px 0 26px}.quick button')
r('/* ---------- modals ---------- */',r'''/* ---------- overview, courses and SOP guide ---------- */
const EVID={Food:"your MS in Food Processing and Preservation and your sweet-potato-leaf ingredient work",Chemistry:"your BSc in Chemistry and daily lab work with HPLC, GC–MS and LC–MS",Analytical:"your published ATR-FTIR and chemometrics method for finding palm oil in milk",
 "AI/Data":"your Python models (neural network, Bayesian optimisation, NSGA-II) for protein extraction",Nutrition:"your high-fat-diet mouse tests on cholesterol and glucose",Biotech:"your enzymatic and ultrasound extraction of plant fibre and protein",
 Bioeconomy:"turning sweet-potato-leaf waste into a food ingredient",Agriculture:"giving value to leaves that farmers throw away","Food safety":"detecting adulteration in milk with FTIR and chemometrics","Product design":"your food product development work",Environment:"cutting food waste by reusing leaves"};
function sopSteps(d){const phd=isPhd(d),f=(d.fields||[]).filter(x=>EVID[x]).slice(0,3),ev=(f.length?f:["Food","Analytical"]).map(x=>EVID[x]),fit=d.fit||{},C=(d.courses||[]).slice(0,3),TP=(d.topics||[]).slice(0,3);
 const name=C.length?`Name 2–3 courses and say what each adds to your work: ${C.join("; ")}.`:TP.length?`Name the project's own topics and link each to something you have done: ${TP.join("; ")}.`:"Open the official page, choose 2–3 courses or lab topics, and say what each adds to your work.";
 return [["1. Opening (2–3 sentences)",`Start with one real problem you worked on, not with your childhood. Use this: ${ev[0]}. End by saying what you still cannot answer.`],
 ["2. Proof (one paragraph)",`Show two results, with a number for each: ${ev.slice(0,2).join("; and ")}. Mention your paper or a manuscript once.`],
 [phd?"3. Why this project (longest paragraph)":"3. Why this programme (longest paragraph)",`${name}${/Prof|Dr/.test(d.hosts||"")?" Write one sentence about a recent paper from "+((d.hosts.match(/(?:Prof\.?|Dr\.?) [^,·]+?(?= and |,|·|\)|$)/)||["the supervisor"])[0])+".":""}`],
 [phd?"4. Why a PhD now":"4. Why a second master's",phd?"Your MS gave you the methods and one clear question. Say that this position gives you the time, equipment and supervision to answer it.":"Say plainly what your first MS did not teach and this one does. Never write that you want to repeat your studies."+(fit.sop&&fit.sop!=="—"?" Your angle: "+fit.sop.replace(/\.$/,"")+".":"")],
 ["5. Your weak point (1–2 sentences)",(fit.weak=(fit.gaps||[]).find(x=>!/compet|places|seats|stipend|fee|quota|closes|advert|deadline/i.test(x)))?`They may ask about this: ${fit.weak.replace(/\.$/,"")}. Answer it with evidence, then move on.`:"Your BSc CGPA is 3.049. Point to your MS CGPA of 3.516 and your publications, then move on."],
 ["6. After the degree",/Government|Erasmus|Foundation/.test(d.type||"")?"Give one concrete plan for Bangladesh, and use Aspire Bangladesh as proof that you can lead people. Keep it to 3–4 sentences.":"Say which research problem you want to work on next. Keep leadership to one sentence."]]}
function sopRules(d){const t=(d.type||"")+" "+(d.name||""),L=[],doc=(d.docs||[]).filter(x=>/letter|statement|sop|essay|plan|objective/i.test(x)&&!/recommend|MOI|LoR/i.test(x));if(doc.length)L.push("Documents to write: "+doc.join("; ")+".");
 if(/Erasmus/.test(t))L.push("Explain why you want each country and university on the route, not only the scholarship.");
 if(/GKS|Global Korea/.test(t))L.push("The personal statement and the study plan are separate. Put research goals and Korean language plans in the study plan.");
 if(/MEXT/.test(t))L.push("The research plan matters most. Agree it with a Japanese professor first.");
 if(/Chevening|Commonwealth/.test(t))L.push("Use separate short essays with real examples of leadership and impact in Bangladesh.");
 if(d.region==="USA")L.push("Name 2–3 professors whose work you have read, and say which lab you would join first.");
 if(isPhd(d)&&isProf(d))L.push("This is a job or project application: keep the letter to one page and answer the advert's requirements in the same order.");
 L.push("Check the official word or page limit before you write.","Use your own words. Do not send the same letter to two places.");return L}
function studyBlock(d){const C=d.courses||[],T=d.topics||[],u=d.curriculum||d.official||d.apply;
 return `<div class="block"><h3>Overview and ${isPhd(d)&&!C.length?"project topics":"courses"}</h3><div class="callout">${d.about?`<p style="margin-top:0">${esc(d.about)}</p>`:`<p style="margin-top:0">${esc(d.name)}, ${esc(d.hosts||"")}. Fields: ${esc((d.fields||[]).join(", "))}.</p>`}
 ${T.length?`<b>Project topics</b><div class="pills">${T.map(x=>`<span>${esc(x)}</span>`).join("")}</div>`:""}${C.length?`<b>Courses named on the official pages</b><div class="pills">${C.map(x=>`<span>${esc(x)}</span>`).join("")}</div>`:T.length?"":`<p class="note">The robot has not found a course list yet. Look for “Curriculum” or “Courses” on the official page.</p>`}
 ${u?`<a class="btn sm" href="${esc(u)}" target="_blank" rel="noopener">${C.length?"Check the course page":"Open the official page"} ${ico("out")}</a>`:""}${C.length?`<p class="note">Collected automatically, so check the names before you use them.</p>`:""}</div></div>
 <div class="block"><h3>SOP guide for this ${isPhd(d)?"position":"programme"}</h3><div class="callout good"><ol class="sect" style="list-style:none;padding-left:0">${sopSteps(d).map(([a,b])=>`<li><b>${esc(a)}</b>${esc(b)}</li>`).join("")}</ol></div>
 <div class="callout care" style="margin-top:10px"><b>Rules for this one</b><ul class="list">${sopRules(d).map(x=>`<li>${esc(x)}</li>`).join("")}</ul></div>
 <div class="row" style="margin-top:10px"><button class="btn go" data-act="letter" data-id="${d.id}">${ico("doc")}Draft my letter</button><button class="btn" data-act="copysop" data-id="${d.id}">Copy this guide</button></div></div>`}
/* ---------- modals ---------- */''')
r(' <div class="block"><h3>${a?"Your checklist"',' ${studyBlock(d)}\n <div class="block"><h3>${a?"Your checklist"')
r('  letter(){letter(d.id)},','  copysop(){const x=byId(d.id);navigator.clipboard.writeText(x.name+"\\n\\n"+sopSteps(x).map(p=>p.join("\\n")).join("\\n\\n")+"\\n\\nRules\\n- "+sopRules(x).join("\\n- ")).then(()=>toast("SOP guide copied"),()=>toast("Copy did not work in this browser"))},\n  letter(){letter(d.id)},')
r('[Add 2–3 sentences on the specific courses, track or professors you want, using the programme website.]','${(d.courses||[]).length?"[Say what these add to your work: "+d.courses.slice(0,3).join("; ")+".]":(d.topics||[]).length?"[Link your experience to the project topics: "+d.topics.slice(0,3).join("; ")+".]":"[Add 2–3 sentences on the specific courses, track or professors you want, using the programme website.]"}')
t.write_text(s,encoding='utf-8')

# ---- config + notifier
c=json.loads((R/'config.json').read_text())
c['track_ids']+=["phd-wur-protein","phd-wur-fungal","phd-boku-ohmic","phd-inphinit","phd-lund-food","phd-aarhus-flavour","phd-su-hrms","phd-sh","phd-gks","phd-teagasc"]
c['rss_feeds']+=["https://news.google.com/rss/search?q=PhD+position+%22food+science%22+funded+2027&hl=en","https://news.google.com/rss/search?q=PhD+position+%22analytical+chemistry%22+OR+%22food+chemistry%22+funded+2027&hl=en","https://phdfinder.com/feed/","https://agristok.net/feed/","https://researchersjob.com/feed/","https://opportunitiesforyouth.org/feed/"]
k=c['keywords']; k['funding']+=["funded","salary","salaried","studentship","doctoral position","phd position"]; k['level']+=["phd","ph.d","doctoral","doctorate"]; k['exclude'].remove('phd only')
(R/'config.json').write_text(json.dumps(c,ensure_ascii=False,indent=1))
n=R/'notifier.py'; s=n.read_text()
r("fully funded master's leads","fully funded master's and PhD leads"); r('Runs once a day (GitHub Actions)','Runs every 3 hours (GitHub Actions; at most one email a day)')
r('"found": TODAY.isoformat(), "snippet"','"found": TODAY.isoformat(),\n                            "degree": "PhD" if re.search(r"(?i)\\bph\\.?d|doctora", it["title"]) else "MS", "snippet"')
a=s.index('    digest_day = TODAY'); b=s.index('    state["last_run"]')
s=s[:a]+'''    # news found between emails is kept, so the page can update often while the email stays once a day
    pend = state.setdefault("pending", {"leads": [], "changed": [], "broken": [], "added": []})
    pend["leads"] += leads
    pend["changed"] += [c for c in changed if c["url"] not in {x["url"] for x in pend["changed"]}]
    pend["broken"] += broken
    pend["added"] += [d["id"] for d in added]
    hour = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=6)).hour
    forced = "--force-email" in sys.argv
    if forced or (state.get("last_email") != TODAY.isoformat() and hour >= CFG.get("email_hour", 8)):
        leads, changed, broken = pend["leads"], pend["changed"], pend["broken"]
        added = [d for d in data if d["id"] in set(pend["added"]) and eligible(d)]
        digest_day = TODAY.weekday() == CFG.get("digest_weekday", 0)  # 0 = Monday
        if added or hits or leads or changed or broken or digest_day or forced:
            bits = [f"{len(added)} new fully funded match(es)" if added else "", f"{len(hits)} reminder(s)" if hits else "", f"{len(leads)} new lead(s)" if leads else "",
                    f"{len(changed)} page change(s)" if changed else "", f"{len(broken)} broken link(s)" if broken else ""]
            subj = "Scholarships: " + (", ".join(b for b in bits if b) or "weekly summary")
            send(subj, email_html(hits, upcoming, leads, changed, broken, picks, added))
        state["last_email"] = TODAY.isoformat()
        state["pending"] = {"leads": [], "changed": [], "broken": [], "added": []}
    else:
        log("email already handled today, or before the email hour")
'''+s[b:]
n.write_text(s)
b=R/'tools/build_site.py'; s=b.read_text()
r('"fit", "verify"):','"fit", "verify", "degree", "prof"):'); b.write_text(s)
m=R/'CLAUDE.md'; s=m.read_text()
r("- Only add **fully funded** master's (tuition + living)","- Every entry needs `degree` (\"MS\", \"PhD\" or \"Both\") and `prof` (true when a professor, lab or project pays; the page's Professor-funded filter uses it). PhD ids start with `phd-` and short names with `PhD · `.\n- Only add **fully funded** master's and PhD positions (tuition + living, or a salaried PhD job)"); m.write_text(s)
q=R/'README.md'; s=q.read_text()
r('Runs every morning at 08:00 Dhaka on','Runs every 3 hours (email at most once a day, after 08:00 Dhaka) on'); r("*fully funded master's*","*fully funded master's and PhD*"); q.write_text(s)

# ==== finder
(R/'data/auto.json').write_text('[]'); (R/'data/details.json').write_text('{}'); (R/'data/professors.json').write_text('[]')
c=json.loads((R/'config.json').read_text())
S=lambda name,url,match="",country="",type="html",pages=0:{k:v for k,v in dict(name=name,type=type,url=url,match=match,country=country,pages=pages).items() if v}
c.update(auto_min_fit=72,max_open=60,max_auto=80,email_hour=8,sources=[
 S("PhDFinder","https://phdfinder.com/feed/",type="rss"),S("PhDFinder (food)","https://phdfinder.com/?s=food&feed=rss2",type="rss",pages=3),S("PhDFinder (analytical chemistry)","https://phdfinder.com/?s=analytical+chemistry&feed=rss2",type="rss",pages=2),
 S("Agristok","https://agristok.net/feed/",type="rss"),S("ResearchersJob","https://researchersjob.com/feed/",type="rss"),S("ResearchersJob (food)","https://researchersjob.com/?s=food&feed=rss2",type="rss",pages=3),
 S("Opportunities for Youth","https://opportunitiesforyouth.org/feed/",type="rss"),S("Scholars4Dev","https://www.scholars4dev.com/feed/",type="rss"),S("Opportunity Desk","https://opportunitydesk.org/feed/",type="rss"),
 S("EURAXESS (food)","https://euraxess.ec.europa.eu/jobs/search?keywords=food%20science",r"/jobs/\d+"),S("EURAXESS (food chemistry)","https://euraxess.ec.europa.eu/jobs/search?keywords=food%20chemistry",r"/jobs/\d+"),S("EURAXESS (analytical chemistry)","https://euraxess.ec.europa.eu/jobs/search?keywords=analytical%20chemistry",r"/jobs/\d+"),
 S("PhDScanner (food)","https://www.phdscanner.com/phd-vacancies/standard/discipline/Food-Sciences-and-Technology","/opportunities/"),S("PhDScanner (chemistry)","https://www.phdscanner.com/phd-vacancies/standard/discipline/Chemistry-(Organic,-Inorganic)","/opportunities/"),
 S("Wageningen University","https://www.wur.nl/en/jobs/vacancies.htm","/vacancy/","Netherlands"),S("Aarhus University","https://phd.tech.au.dk/for-applicants/apply-here","saeropslag","Denmark"),S("University of Copenhagen","https://employment.ku.dk/phd/","show=","Denmark"),
 S("Lund University","https://lu.varbi.com/en/","jobID","Sweden"),S("Stockholm University","https://su.varbi.com/en/","jobID","Sweden"),
 S("Academic Positions (food)","https://academicpositions.com/jobs/position/phd/field/food-science","/ad/"),S("Academic Positions (chemistry)","https://academicpositions.com/jobs/position/phd/field/chemistry","/ad/"),
 S("PhDScanner (Wageningen)","https://www.phdscanner.com/phd-vacancies/standard/Netherlands/Wageningen-University-and-Research","/opportunities/","Netherlands"),S("PhDScanner (Denmark)","https://www.phdscanner.com/phd-vacancies/standard/Denmark","/opportunities/","Denmark"),
 S("ApplyKite (USA professors)","https://www.applykite.com/search/positions/all/united-states/nutrition","/positions/","USA"),S("ApplyKite (Germany)","https://www.applykite.com/search/positions/all/germany/nutrition","/positions/","Germany"),
 S("AcademicTransfer (Netherlands)","https://www.academictransfer.com/en/jobs/?q=food","/jobs/","Netherlands"),S("Nature Careers","https://www.nature.com/naturecareers/jobs/chemistry/phd-position/","/job/"),S("KU Leuven","https://www.kuleuven.be/personeel/jobsite/jobs/phd?lang=en","/jobs/","Belgium"),
 S("Max Planck","https://www.mpg.de/jobboard","","Germany"),S("DTU","https://www.dtu.dk/english/about/job-and-career/vacant-positions","","Denmark"),S("SLU","https://www.slu.se/en/about-slu/work-at-slu/jobs-vacancies/","","Sweden"),
 S("Scholar Idea","https://scholaridea.com/feed/",type="rss"),S("VacancyEdu","https://vacancyedu.com/feed/",type="rss"),S("Opportunities Corners","https://opportunitiescorners.com/feed/",type="rss"),
 S("jobs.ac.uk","https://www.jobs.ac.uk/search/?keywords=food+science+phd","/job/")])
(R/'config.json').write_text(json.dumps(c,ensure_ascii=False,indent=1))

n=R/'notifier.py'; s=n.read_text()
r('from email.mime.text import MIMEText\n','from email.mime.text import MIMEText\n\nimport finder\n')
r('STATE_PATH = os','AUTO_PATH = os.path.join(ROOT, "data", "auto.json")\nDETAILS_PATH = os.path.join(ROOT, "data", "details.json")\nPROFS_PATH = os.path.join(ROOT, "data", "professors.json")\nSTATE_PATH = os')
r('    picks = top_picks(data)\n','    picks = top_picks(data)\n    auto, auto_new, sources, details = finder.run(CFG, state, data, load_json(AUTO_PATH, []), load_json(DETAILS_PATH, {}), TODAY, fetch, parse_feed, log)\n    json.dump(auto, open(AUTO_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)\n    json.dump(details, open(DETAILS_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)\n    profs = finder.professors(state, load_json(PROFS_PATH, []), TODAY, fetch, log)\n    json.dump(profs, open(PROFS_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)\n')
r('"records": data,\n','"records": data + auto, "sources": sources,\n')
r('"broken": [], "added": []})\n    pend["leads"]','"broken": [], "added": [], "auto": []})\n    pend["auto"] = pend.get("auto", []) + [d["id"] for d in auto_new]\n    pend["leads"]')
r('    if forced or (state.get("last_email") != TODAY.isoformat() and hour >= CFG.get("email_hour", 8)):\n','    awake, daily = hour >= CFG.get("email_hour", 8), state.get("last_email") != TODAY.isoformat()\n    fresh = bool(pend["added"] or pend["auto"])   # a new match is emailed on the same run; everything else once a day\n    if forced or (awake and (daily or fresh)):\n')
r('        added = [d for d in data if d["id"] in set(pend["added"]) and eligible(d)]\n','        added = [d for d in data if d["id"] in set(pend["added"]) and eligible(d)]\n        found = [d for d in auto if d["id"] in set(pend["auto"])]\n        if not (daily or forced):\n            hits, upcoming, picks = [], [], []\n')
r('digest_day = TODAY.weekday() == CFG.get("digest_weekday", 0)','digest_day = daily and TODAY.weekday() == CFG.get("digest_weekday", 0)')
r('        if added or hits or','        if added or found or hits or')
r('bits = [f"{len(added)} new fully','bits = [f"{len(found)} new match(es) found" if found else "", f"{len(added)} new fully')
r('email_html(hits, upcoming, leads, changed, broken, picks, added))','email_html(hits, upcoming, leads, changed, broken, picks, added, found))')
r('state["pending"] = {"leads": [], "changed": [], "broken": [], "added": []}','state["pending"] = {"leads": [], "changed": [], "broken": [], "added": [], "auto": []}')
r('broken=(), picks=(), added=()):','broken=(), picks=(), added=(), found=()):')
r('    if picks:\n','    if found:\n        parts.append(f"<h3>New matches found automatically ({len(found)})</h3><p style=\'color:#5C6B63\'>Not checked by a person yet. Read the advert and confirm the funding first.</p>" + "".join(card(d, {"Both": "MASTER\'S OR PHD", "MS": "MASTER\'S"}.get(d["degree"], "PHD") + " · " + "; ".join(d["fit"]["why"][:2])) for d in found))\n    if picks:\n')
r('        log(f"DRY RUN','        if os.environ.get("GITHUB_ACTIONS"):   # no Gmail password saved: let GitHub send the email instead\n            text = re.sub(r"(?is)<a [^>]*href=[\'\\"]([^\'\\"]+)[^>]*>(.*?)</a>", r"[\\2](\\1)", body_html)\n            text = re.sub(r"(?i)<h[23][^>]*>", "\\n\\n### ", text)\n            text = re.sub(r"(?i)</?(div|p|tr|table|h2|h3)[^>]*>", "\\n", text)\n            text = html.unescape(re.sub(r"<[^>]+>", " ", text))\n            text = re.sub(r"\\n\\s*\\n+", "\\n\\n", re.sub(r"[ \\t]+", " ", text)).strip()\n            open(os.path.join(ROOT, "state", "notify.md"), "w", encoding="utf-8").write(f"@{CFG.get(\'github_user\', \'shaadmank21\')} **{subject}**\\n\\n{text}"[:60000])\n        log(f"DRY RUN')
n.write_text(s)
g=R/'.gitignore'; g.write_text(g.read_text().rstrip()+"\nstate/notify.md\n")
b=R/'tools/build_site.py'; s=b.read_text()
r('    checked = max(','    auto_path = ROOT / "data/auto.json"      # written by finder.py; never edit it by hand\n    auto = json.loads(auto_path.read_text(encoding="utf-8")) if auto_path.exists() else []\n    det_path = ROOT / "data/details.json"     # overview and course names, also from finder.py\n    det = json.loads(det_path.read_text(encoding="utf-8")) if det_path.exists() else {}\n    full = [{**d, "about": x["about"], "courses": x["courses"], "curriculum": x["url"]} if (x := det.get(d["id"])) else d for d in data + auto]\n    checked = max(')
r('enc(data))','enc(full))'); r('.replace("/*__BUILT__*/", built)','.replace("/*__BUILT__*/", built).replace("/*__PROFS__*/[]", enc(json.loads((ROOT / "data/professors.json").read_text(encoding="utf-8")) if (ROOT / "data/professors.json").exists() else []))'); r('if feed.get("records") != data:','if feed.get("records") != full:'); r('feed["records"] = data\n','feed["records"] = full\n'); b.write_text(s)
m=R/'CLAUDE.md'; s=m.read_text().rstrip()+"\n- `data/auto.json`, `data/details.json` and `data/professors.json` are written by `finder.py` every few hours. Do not edit them. When you have verified one of the openings, add it to `data/opportunities.json`; the duplicate disappears by itself.\n"; m.write_text(s)
q=R/'README.md'; s=q.read_text()
r('4. **Checks every link','4. **Finds matching openings by itself** (`finder.py`, no AI service): reads the sites under `sources` in `config.json` and your LinkedIn alert emails,\n   scores each one against the profile, and adds the good ones to the desk as "Found automatically".\n4. **Checks every link'); q.write_text(s)

s=t.read_text(encoding='utf-8')
r('[3,"Watchlist","Not yet confirmed for the 2027 intake."]','[3,"Found automatically","The finder adds these by itself and no person has checked them. Read the advert and confirm the funding before you apply."]')
r('3:"Watchlist"}','3:"Not checked yet"}'); r('<i class="d"></i>Watchlist</span>','<i class="d"></i>Not checked yet, confirm funding</span>')
r('`<span class="badge deg ${hasPhd(d)?"phd":""}">','`${d.auto?\'<span class="badge new">Auto-found</span> \':""}<span class="badge deg ${hasPhd(d)?"phd":""}">')
r('${phdHome()}<h2>Best','${autoHome()}${phdHome()}<h2>Best')
r('function phdHome(){','function autoHome(){const L=ALL.filter(d=>d.auto&&(left(d)==null||left(d)>=0)).sort((a,b)=>String(b.found).localeCompare(a.found)||pm(b).total-pm(a).total);\n return L.length?`<h2>Found automatically <small>newest first, not checked by a person yet</small></h2>${L.slice(0,4).map(d=>ticket(d)).join("")}<div style="height:26px"></div>`:""}\nfunction phdHome(){')
r('const base=new Map(DATA0','if(recs.length){const ids=new Set(recs.map(r=>r&&r.id));S.extra=S.extra.filter(x=>!x.auto||ids.has(x.id)||S.saved[x.id])}\n if(j.sources)S.sources=j.sources;\n const base=new Map(DATA0')
a0=s.index('<ol class="steps"><li>Every 3 hours'); a1=s.index('</ol></details>',a0)
s=s[:a0]+'<ol class="steps"><li>About every 3 hours, a free robot on GitHub reads the sites below, opens each promising advert and scores it against your profile. It needs no Claude and no computer.</li><li>Good matches appear here as “Found automatically”. New ones are emailed on the same run, between 8:00 and midnight.</li><li>It also checks official pages, deadlines and links.</li><li>LinkedIn does not allow robots, so the robot reads LinkedIn job alerts from your own email instead (see the card on the Today page).</li></ol>${(S.sources||[]).length?`<table class="t"><tr><th>Source</th><th>Last run</th></tr>${S.sources.map(x=>`<tr><td>${esc(x.name)}</td><td>${x.ok?x.items+" read":"Not reachable"}</td></tr>`).join("")}</table>`:""}'+s[a1+5:]
r('One step left: daily email','Optional: add LinkedIn and Gmail')
r('Your list already updates itself. To also get the 8:00 email at ${esc(S.email)}:','Your list updates itself and GitHub emails you new matches. To add LinkedIn, and get the emails at ${esc(S.email)}:')
r('<ol class="steps" style="margin:0 0 10px;padding-left:18px;font-size:14px">','<ol class="steps" style="margin:0 0 10px;padding-left:18px;font-size:14px"><li>On LinkedIn, search jobs for <b>PhD food science</b> and <b>PhD analytical chemistry</b>, and turn on a daily email alert for each. The alerts must go to the same Gmail.</li>')
r('A file on your computer can\'t search the web by itself. The free daily emailer (scholarship-desk-notifier.zip) runs on GitHub, checks official pages and links, finds new matching scholarships and emails you. This desk then reads its results whenever you\'re online.','A free robot on GitHub finds new matching openings, checks deadlines and links, and emails you. This page reads its results every hour while it is open.')
r('@media print{','@media (max-width:1300px){.cols{grid-template-columns:1fr}}@media print{')
r('.quick{display:grid;grid','.jump{display:flex;gap:6px;overflow-x:auto;position:sticky;top:58px;background:var(--paper);padding:10px 0;z-index:1}.jump button{border:1px solid var(--line);background:var(--surface);border-radius:99px;padding:7px 13px;font-size:13.5px;font-weight:600;white-space:nowrap}.jump button:hover{border-color:var(--field);color:var(--field)}.block{scroll-margin-top:116px}.setup summary{padding:2px 0}.setup[open] summary{margin-bottom:8px}.quick{display:grid;grid')
r(' <div class="block"><h3>At a glance</h3>',' <div class="jump" role="group" aria-label="Go to a section">${[["At a glance","Key facts"],["Overview","Overview and courses"],["SOP guide","SOP guide"],["Why it fits","Why it fits you"],[a?"Your checklist":"What you","Checklist"],["Source","Source"]].map(([k,l])=>`<button data-jump="${k}">${l}</button>`).join("")}</div>\n <div class="block"><h3>At a glance</h3>')
r('[data-act],[data-deg]','[data-act],[data-jump],[data-deg]')
r(' if(d.deg){',' if(d.jump){const h=[...document.querySelectorAll("#sheet h3")].find(x=>x.textContent.startsWith(d.jump));if(h)h.parentElement.scrollIntoView({behavior:"smooth",block:"start"});return}\n if(d.deg){')
i=s.index('<h2 style="font-size:17px;margin:0 0 6px">Optional: add LinkedIn and Gmail</h2>'); s=s.replace('<h2 style="font-size:17px;margin:0 0 6px">Optional: add LinkedIn and Gmail</h2>','<details class="setup"><summary>Optional: add LinkedIn and Gmail alerts</summary>'); j=s.index('Open my live website</a></div>',i)+len('Open my live website</a></div>'); s=s[:j]+'</details>'+s[j:]
r('let ALL=[];','let ALL=[],EVERY=[];')
r('ALL=[...m.values()]}','EVERY=[...m.values()];ALL=EVERY.filter(d=>wants(d,S.want))}')
r('const byId=id=>ALL.find(','const byId=id=>EVERY.find(')
r('function fresh(){return {page:"home",','function fresh(){return {page:"home",want:"all",')
r('function quick(){','''function chooser(){return `<div class="want" role="group" aria-label="Choose your degree"><span>I want a</span>${WANT.map(([k,l])=>`<button class="${S.want===k?"on":""}" aria-pressed="${S.want===k}" data-want="${k}">${l}<i class="num">${EVERY.filter(d=>(left(d)==null||left(d)>=0)&&wants(d,k)).length}</i></button>`).join("")}</div>`}
function quick(){''')
r('.quick{display:grid;grid','.want{display:flex;align-items:center;gap:8px;margin:0 0 18px}.want span{font:700 17px var(--display);margin-right:4px}.want button{border:2px solid var(--line);background:var(--surface);border-radius:14px;padding:12px 22px;font:700 16px var(--display)}.want button.on{background:var(--field);border-color:var(--field);color:var(--paper)}.want i{font:600 13px var(--body);opacity:.8;margin-left:8px}.cov td:first-child{font-weight:600;width:110px}.cov .st{white-space:nowrap;font-weight:700;font-size:13px}.cov .yes{color:var(--field)}.cov .no{color:var(--chili)}.cov .self,.cov .ask{color:var(--muted)}.dates{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:10px}@media (max-width:560px){.dates{grid-template-columns:1fr 1fr}}.dates div{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:10px 12px}.dates label{display:block;font-size:12.5px;color:var(--muted)}.quick{display:grid;grid')
r('Data checked ${esc(BUILT)}.`)+hero+','Data checked ${esc(BUILT)}.`)+chooser()+hero+')
r('Fully eligible first, then those with a warning.`)+\n','Fully eligible first, then those with a warning.`)+chooser()+\n')
r('[data-act],[data-jump]','[data-act],[data-want],[data-jump]')
r(' if(d.jump){',' if(d.want){S.want=d.want;if(d.go){S.f=fresh().f;S.page="explore";scrollTo(0,0)}save();render();return}\n if(d.jump){')
# dates, money and how to apply, for every opening
r('/* ---------- overview, courses and SOP guide ---------- */',r'''/* ---------- dates, money, how to apply ---------- */
function guideBlock(d){const F=d.funding||{},x=dl(d),op=d.opens||"",day=t=>t.replace(/^\d{4}-\d\d-\d\d/,m=>fmt(new Date(m+"T12:00"))),st=stipend(d);
 const T=[["Applications open",op?day(op):"Check the official page"],["Apply by",x?fmt(x)+(d.dateStatus==="expected"?" (estimate)":"")+(d.deadlineTime?", "+d.deadlineTime:""):"No date given, apply soon"],["Start preparing",x?fmt(new Date(Math.max(today().getTime(),x.getTime()-40*DAY))):"Now"],["Result",d.result||"Not stated"],["Classes or work start",d.intake||"Not stated"],["Length",d.duration||"Not stated"]];
 const L={yes:"Covered",self:"From your stipend",no:"You pay",ask:"Ask first"},M=[["Tuition",F.tuition,covState(F.tuition)],["Living costs",st.main+(st.sub?" ("+st.sub+")":""),"yes"],["Travel",F.travel,covState(F.travel)],["Housing",F.housing,covState(F.housing)],["Insurance",F.insurance,covState(F.insurance)],["Application fee",(d.fee||{}).text,(d.fee||{}).free===true?"none":(d.fee||{}).free===false?"no":"ask"],["Visa","Usually paid by you. Ask if it is refunded.","ask"]];
 return `<div class="block"><h3>Dates and money</h3><div class="dates">${T.map(([a,b])=>`<div><label>${a}</label><b>${esc(b)}</b></div>`).join("")}</div>
 <div class="panel"><table class="t cov"><tr><th>Cost</th><th>What the source says</th><th>Who pays</th></tr>${M.map(([a,b,s])=>`<tr><td>${a}</td><td>${esc(b||"Not stated")}</td><td class="st ${s==="none"?"yes":s}">${s==="none"?"No fee":L[s]}</td></tr>`).join("")}</table></div>
 <p class="note">${F.total?"In total: "+esc(F.total)+". ":""}Confirm every amount on the official page before you apply.</p></div>
 <div class="block"><h3>How to apply, step by step</h3><div class="callout"><ol class="steps">${[...((d.fit||{}).plan||[]),`Prepare: ${(d.docs||[]).slice(0,6).join("; ")||"CV, letter, transcripts, IELTS report"}.`,"Fill in the official form and upload everything at least 2 days before the deadline.","Save the confirmation email."].map(t=>`<li>${esc(t)}</li>`).join("")}</ol></div></div>`}
/* ---------- overview, courses and SOP guide ---------- */''')
r(' ${studyBlock(d)}\n',' ${guideBlock(d)}${studyBlock(d)}\n')
r('["Overview","Overview and courses"]','["Dates and money","Dates and money"],["How to apply","How to apply"],["Overview","Overview and courses"]')
# ---- professors page and email tracker
r('const BUILT=','const PROFS=/*__PROFS__*/[];\nconst BUILT=')
r('<symbol id="i-search"','<symbol id="i-user" viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/></symbol>\n <symbol id="i-search"')
r('["apps","My applications","folder"]','["profs","Professors","user"],["apps","My applications","folder"]')
r('explore:vExplore,apps:vApps','explore:vExplore,profs:vProfs,apps:vApps')
r('grid-template-columns:repeat(5,1fr);position:fixed','grid-template-columns:repeat(6,minmax(0,1fr));position:fixed')
r('.quick{display:grid;grid','.pcard{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:16px 18px;margin-bottom:10px}.pcard .btn.plain{white-space:normal;text-align:left;height:auto}.sec{min-width:0}.sec>.panel{overflow-x:auto}.pcard h3{font:700 17px var(--display);margin:0}.pcard .uni{color:var(--muted);font-size:14px;margin:2px 0 8px}.pcard ul{margin:8px 0 12px;padding-left:18px;font-size:14px}.pcard li{margin:4px 0}.quick{display:grid;grid')
r('/* ---------- MY APPLICATIONS ---------- */',r'''/* ---------- PROFESSORS ---------- */
const CN={NL:"Netherlands",DK:"Denmark",SE:"Sweden",NO:"Norway",FI:"Finland",BE:"Belgium",DE:"Germany",AT:"Austria",CH:"Switzerland",IE:"Ireland",GB:"United Kingdom",FR:"France",ES:"Spain",PT:"Portugal",IT:"Italy",PL:"Poland",CZ:"Czechia",HU:"Hungary",EE:"Estonia",GR:"Greece",US:"United States",CA:"Canada",KR:"South Korea",JP:"Japan",SA:"Saudi Arabia",TR:"Türkiye"};
const TEV={"By-product valorisation":"my MS thesis turned sweet-potato-leaf waste into a functional food ingredient","Functional foods and bioactives":"my MS thesis tested a sweet-potato-leaf ingredient in high-fat-diet mice","LC-MS and food analysis":"I co-authored an ATR-FTIR and chemometrics method for finding palm oil in milk (Food Analytical Methods, 2025)","Machine learning in food":"I built neural network and Bayesian optimisation models in Python for protein extraction from sweet potato leaves","Plant proteins":"I worked on protein extraction from sweet potato leaves and modelled the process in Python","Ultrasound and enzyme extraction":"my MS thesis used ultrasound and enzymes to extract food ingredients from sweet potato leaves","Dietary fibre and health":"my MS thesis tested a plant-leaf ingredient for cholesterol and glucose effects in high-fat-diet mice","Food safety":"I co-authored a method for detecting palm-oil adulteration in milk (Food Analytical Methods, 2025)"};
let PF={topic:"All",cc:"All",n:20};
/* professors named in the openings on this desk */
function openProfs(){const out=[];EVERY.filter(d=>isProf(d)&&(left(d)==null||left(d)>=0)).forEach(d=>{((d.hosts||"").match(/(?:Prof\.?|Dr\.?) (?:[A-ZÀ-Ý][\wÀ-ÿ.'’-]+ ?(?:van |de |der )?){2,4}/g)||[]).slice(0,1).forEach(n=>out.push({ti:/^Dr/.test(n)?"Dr":"Professor",name:n.replace(/^(Prof|Dr)\.? /,"").trim(),inst:(d.name.split(" – ").pop()||"").replace(/\(.*\)/,"").trim(),cc:(d.flags||[])[0],open:d,topics:[],papers:[]}))});return out}
const tracked=p=>S.profs.find(x=>x.n===p.name);
const since=iso=>iso?Math.floor((today()-new Date(iso+"T00:00"))/DAY):null;
const followUps=()=>S.profs.map((p,i)=>({p,i,d:since(p.at)})).filter(x=>x.p.s==="Emailed"&&x.d!=null&&x.d>=10);
function followBox(){const L=followUps();return L.length?`<div class="callout care" style="margin-bottom:18px"><b>${L.length} professor${L.length>1?"s have":" has"} not replied for 10 days or more</b><ul class="list">${L.map(x=>`<li>${esc(x.p.n)}, emailed ${x.d} days ago <button class="btn sm" data-act="follow" data-id="${x.i}">Draft a follow-up</button></li>`).join("")}</ul></div>`:""}
function pcard(p,key){const t=tracked(p),d=p.open;return `<article class="pcard"><h3>${esc(p.name)} ${flag(p.cc)}</h3><div class="uni">${esc(p.inst)}${CN[p.cc]?", "+CN[p.cc]:""}</div>
 ${d?`<span class="badge deg phd">Has an open place</span> <button class="btn sm plain" data-open="${d.id}">${esc(d.short.replace(/^PhD · /,""))}${dl(d)?", closes "+fmt(dl(d),{day:"numeric",month:"short"}):""}</button>`:`<div class="pills">${p.topics.map(x=>`<span>${esc(x)}</span>`).join("")}</div><ul>${p.papers.slice(0,3).map(x=>`<li>${x.u?`<a href="${esc(x.u)}" target="_blank" rel="noopener">${esc(x.t)}</a>`:esc(x.t)} (${x.y})</li>`).join("")}</ul>`}
 <div class="row" style="margin-top:10px"><button class="btn sm go" data-act="pmail" data-id="${key}">${ico("doc")}Draft an email</button><a class="btn sm" href="https://www.google.com/search?q=${encodeURIComponent('"'+p.name+'" '+p.inst+" email")}" target="_blank" rel="noopener">Find the email ${ico("out")}</a>${t?`<span class="badge new">${esc(t.s)}</span>`:`<button class="btn sm" data-act="ptrack" data-id="${key}">${ico("star")}Track</button>`}</div></article>`}
const profByKey=k=>k[0]==="o"?openProfs()[+k.slice(1)]:PROFS.find(p=>p.id===k);
function vProfs(){const O=openProfs(),tops=["All",...new Set(PROFS.flatMap(p=>p.topics))],ccs=["All",...[...new Set(PROFS.map(p=>p.cc))].sort((a,b)=>String(CN[a]).localeCompare(CN[b]))];
 const L=PROFS.filter(p=>(PF.topic==="All"||p.topics.includes(PF.topic))&&(PF.cc==="All"||p.cc===PF.cc));
 return topbar("Professors","People who work on your topics. Many funded places are never advertised, so a good email can help.")+followBox()+
 `<section class="sec"><h2>Your email tracker <small>${S.profs.length} professor${S.profs.length===1?"":"s"}</small></h2><div class="panel" style="margin-bottom:26px">${S.profs.length?`<table class="t"><tr><th>Professor</th><th>Status</th><th></th></tr>${S.profs.map((p,i)=>`<tr><td><b>${esc(p.n)}</b><div class="note">${esc([p.u,p.e].filter(Boolean).join(", "))}${p.at?`${p.u||p.e?". ":""}${esc(p.s)} on ${fmt(new Date(p.at+"T12:00"),{day:"numeric",month:"short"})}`:""}</div></td><td><select class="inp" data-pst="${i}" aria-label="Status of ${esc(p.n)}">${["To email","Emailed","Replied","Positive","Declined"].map(s=>`<option ${p.s===s?"selected":""}>${s}</option>`).join("")}</select></td><td><button class="btn sm plain" data-prm="${i}" aria-label="Remove ${esc(p.n)}">${ico("x")}</button></td></tr>`).join("")}</table>`:`<p class="note" style="margin:0">Press Track on a professor below. When you choose “Emailed”, the desk reminds you to follow up after 10 days.</p>`}</div></section>
 ${O.length?`<section class="sec"><h2>Professors with an open place <small>${O.length}, from your list</small></h2>${O.map((p,i)=>pcard(p,"o"+i)).join("")}</section>`:""}
 <section class="sec" style="margin-top:26px"><h2>Professors by research topic <small>${L.length}</small></h2>${PROFS.length?`<div class="bar"><select class="inp" id="pfT" aria-label="Topic">${tops.map(x=>`<option value="${esc(x)}" ${PF.topic===x?"selected":""}>${x==="All"?"All topics":esc(x)}</option>`).join("")}</select><select class="inp" id="pfC" aria-label="Country">${ccs.map(x=>`<option value="${x}" ${PF.cc===x?"selected":""}>${x==="All"?"All countries":CN[x]||x}</option>`).join("")}</select></div>${L.slice(0,PF.n).map(p=>pcard(p,p.id)).join("")||`<div class="empty"><b>Nobody here yet</b>Choose another topic or country.</div>`}${L.length>PF.n?`<button class="btn" data-act="pmore">Show 20 more</button>`:""}<p class="note">Found from recent papers in OpenAlex, where they were the last author, usually the group leader. Check their page to confirm they are still there and taking students.</p>`:`<div class="empty"><b>The robot has not searched yet</b>It adds professors a few at a time after your website goes live. The full list takes about two days.</div>`}</section>`}
function pmail(p,follow){const tp=p.topics&&p.topics[0]||"",d=p.open,paper=p.papers&&p.papers[0],ev=TEV[tp]||(d?"my MS thesis turned sweet-potato-leaf waste into a functional food ingredient, using HPLC, LC–MS and Python models":"my work covers food processing and chemistry");
 const deg=S.want==="ms"?"master's":S.want==="phd"?"PhD":"[PhD / master's]";
 const txt=follow?`Subject: Following up: ${deg} enquiry from ${ME.name}\n\nDear ${p.ti||"Professor"} ${p.n||p.name},\n\nI wrote to you on ${p.at?fmt(new Date(p.at+"T12:00")):"[date]"} about ${deg} study in your group. I know you receive many emails, so here is my question again in one line: do you expect to have a funded place for a ${deg} student in 2027?\n\nMy CV is attached again. If there is no place, a short “no” is also helpful.\n\nKind regards,\n${ME.name}\n${ME.email}`:
 `Subject: ${d?"Application for "+d.short.replace(/^PhD · /,""):deg+" enquiry"}${tp?": "+tp.toLowerCase().replace("lc-ms","LC–MS"):""}\n\nDear ${p.ti||"Professor"} ${p.name},\n\n${paper?`I am writing about your ${paper.y} paper, “${paper.t}”. [Read it first, then write one sentence on a result or method that interested you.]`:`I am writing about ${d?"your advertised place, “"+d.name.split(" – ")[0]+"”":"your research"}. [Read one recent paper and write one sentence on what interested you.]`}\n\nI am ${ME.name} from Bangladesh. I hold an MS in Food Processing and Preservation and a BSc in Chemistry from HSTU. Closest to your work, ${ev}. I have worked with HPLC, GC–MS, LC–MS, FTIR and Python, and my IELTS score is 6.5.\n\n${d?"Is this place still open, and does my background fit what you need?":"Do you expect to have a funded place for a "+deg+" student in 2027? If so, I would like to send a one-page idea."}\n\nMy CV is attached. Thank you for your time.\n\nKind regards,\n${ME.name}\n${ME.email}`;
 modal(`<div class="boxhead"><h3>${follow?"Follow-up":"Email"} for ${esc(p.n||p.name)}</h3><button class="btn sm plain" data-act="mclose" aria-label="Close">${ico("x")}</button></div><div style="padding:16px 18px"><p class="note" style="margin-top:0">Fill in the parts in [brackets] in your own words. Professors ignore copied emails.</p><textarea class="inp" id="letterTxt" aria-label="Email text" style="min-height:340px">${esc(txt)}</textarea><div class="row" style="margin-top:10px"><button class="btn go" data-act="copyletter">Copy email</button></div></div>`,true)}
function track(p){if(!tracked(p)){S.profs.push({n:p.name,ti:p.ti||"Professor",u:p.inst||"",e:"",s:"To email",at:"",topic:(p.topics||[])[0]||""});save()}}
/* ---------- MY APPLICATIONS ---------- */''')
r('S.profs[+d.pst].s=t.value;','S.profs[+d.pst].s=t.value;S.profs[+d.pst].at=t.value==="To email"?"":new Date().toLocaleDateString("en-CA");')
r('  copysop(){','  pmail(){const p=profByKey(d.id);if(p){track(p);if(S.page==="profs")render();pmail(p)}},ptrack(){const p=profByKey(d.id);if(p){track(p);render();toast("Added to your email tracker")}},pmore(){PF.n+=20;render()},follow(){pmail(S.profs[+d.id],true)},\n  copysop(){')
r('document.addEventListener("change",e=>{const t=e.target,d=t.dataset,id=t.id;','document.addEventListener("change",e=>{const t=e.target,d=t.dataset,id=t.id;\n if(id==="pfT"||id==="pfC"){PF[id==="pfT"?"topic":"cc"]=t.value;PF.n=20;render();return}')
r('+chooser()+hero+','+chooser()+followBox()+hero+')
r('gap:2px;font-size:11.5px;font-weight:600','gap:2px;font-size:clamp(9.5px,2.75vw,11.5px);font-weight:600')
t.write_text(s,encoding='utf-8')
