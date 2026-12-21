from pathlib import Path


def render_landing() -> str:
    css = (Path(__file__).parent / "landing.css").read_text(encoding="utf-8")
    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>{css}</style>
</head>
<body>
<div id="landing">
  <nav class="nav">
    <input class="menu-check" id="mobile-menu" type="checkbox">
    <div class="wrap nav-inner">
      <a class="brand" href="#top" aria-label="AI Interviewer home">
        <span class="brand-mark">AI</span>
        <span>AI Interviewer</span>
      </a>
      <div class="nav-links" id="nav-links">
        <a href="#features">Features</a>
        <a href="#how">How it works</a>
        <a href="#scorecard">Scorecard</a>
        <a href="#faq">FAQ</a>
      </div>
      <div class="nav-actions">
        <button class="icon-btn" id="theme-toggle" type="button" aria-label="Switch theme">◐</button>
        <a class="btn btn-outline app-route" href="/login" target="_blank" rel="noopener">Login</a>
        <a class="btn btn-primary app-route" href="/signup" target="_blank" rel="noopener">Sign up</a>
        <a class="btn btn-accent app-route" href="/dashboard?demo=1" target="_blank" rel="noopener">Try Demo</a>
      </div>
      <label class="menu-label" for="mobile-menu" aria-label="Open menu">☰</label>
    </div>
  </nav>

  <main id="top">
    <section class="hero">
      <div class="wrap hero-grid">
        <div>
          <div class="eyebrow">Practice with purpose</div>
          <h1>Be ready when the question comes.</h1>
          <p class="hero-copy">Turn your resume into focused interview practice. Ask better questions, see clearer gaps, and build answers that show real experience.</p>
          <div class="hero-actions">
            <a class="btn btn-accent app-route" href="/dashboard?demo=1" target="_blank" rel="noopener">Try Demo →</a>
            <a class="btn btn-primary app-route" href="/login" target="_blank" rel="noopener">Login</a>
            <a class="btn btn-outline" href="#how">See how it works</a>
          </div>
          <div class="micro">Choose a role. Upload a resume. Begin.</div>
        </div>
        <div class="product-shot" aria-label="AI Interviewer product preview">
          <div class="shot-bar"><i class="dot"></i><i class="dot"></i><i class="dot"></i></div>
          <div class="shot-body">
            <aside class="shot-side">
              <div class="active">Interview</div><div>Resume</div><div>Scorecard</div>
            </aside>
            <div class="shot-main">
              <div class="chat-card">
                <strong>Interviewer</strong>
                <span>Tell me about a project that demonstrates your strongest technical skill.</span>
              </div>
              <div class="chat-card">
                <strong>Your answer</strong>
                <div class="answer-line"></div><div class="answer-line short"></div>
              </div>
              <div class="wave" aria-hidden="true">
                <i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <div class="trust">
      <div class="wrap trust-inner">
        <strong>Built for deliberate practice</strong>
        <div class="trust-items">
          <span>Resume-aware</span><span>Role-specific</span><span>Actionable feedback</span>
        </div>
      </div>
    </div>

    <section id="features">
      <div class="wrap">
        <div class="section-head"><div class="eyebrow">One focused practice loop</div><h2>Prepare around your real profile.</h2><p>Move beyond random interview questions. Practice against the role you want and the experience you have.</p></div>
        <div class="feature-grid">
          <article class="feature"><div class="feature-icon">01</div><h3>Resume-based interviews</h3><p>Use your experience, projects, and skills as the starting point for relevant questions.</p></article>
          <article class="feature"><div class="feature-icon">02</div><h3>Text or video</h3><p>Practice through a text conversation or a live AI avatar workflow.</p></article>
          <article class="feature"><div class="feature-icon">03</div><h3>Adaptive questions</h3><p>Keep the conversation grounded in the target role and your answers.</p></article>
          <article class="feature"><div class="feature-icon">04</div><h3>Answer evaluation</h3><p>Review communication, role fit, technical depth, and resume alignment.</p></article>
          <article class="feature"><div class="feature-icon">05</div><h3>Skill gap analysis</h3><p>Identify areas that need stronger evidence or clearer preparation.</p></article>
          <article class="feature"><div class="feature-icon">06</div><h3>Personal next steps</h3><p>Turn feedback into a practical project, study, or interview-practice plan.</p></article>
        </div>
      </div>
    </section>

    <section id="how">
      <div class="wrap">
        <div class="section-head"><div class="eyebrow">How it works</div><h2>From resume to useful feedback.</h2></div>
        <div class="steps">
          <article class="step"><div class="step-no">01</div><h3>Enter details</h3><p>Share your name and target role.</p></article>
          <article class="step"><div class="step-no">02</div><h3>Upload resume</h3><p>Add your PDF or DOCX resume.</p></article>
          <article class="step"><div class="step-no">03</div><h3>Analyze profile</h3><p>Extract skills, experience, and projects.</p></article>
          <article class="step"><div class="step-no">04</div><h3>Choose mode</h3><p>Use text or video interview practice.</p></article>
          <article class="step"><div class="step-no">05</div><h3>Take interview</h3><p>Answer role and resume-based questions.</p></article>
          <article class="step"><div class="step-no">06</div><h3>Receive scorecard</h3><p>See strengths and areas to improve.</p></article>
          <article class="step"><div class="step-no">07</div><h3>Improve</h3><p>Practice the weaker areas again.</p></article>
        </div>
      </div>
    </section>

    <section id="scorecard">
      <div class="wrap score-layout">
        <div>
          <div class="eyebrow">Scorecard preview</div>
          <h2>Feedback you can act on.</h2>
          <p class="score-copy">Example layout only. Scores shown here are illustrative and are not connected to real interview results.</p>
        </div>
        <div class="score-panel">
          <div class="score-top"><div><strong>Overall performance</strong><div style="color:var(--muted);font-size:12px;margin-top:5px">Example scorecard</div></div><div class="score-ring"><span>78</span></div></div>
          <div class="bars">
            <div class="bar"><span>Technical</span><div class="bar-track"><i style="width:82%"></i></div><b>82</b></div>
            <div class="bar"><span>Communication</span><div class="bar-track"><i style="width:76%"></i></div><b>76</b></div>
            <div class="bar"><span>Resume fit</span><div class="bar-track"><i style="width:74%"></i></div><b>74</b></div>
          </div>
          <div class="chat-card"><strong>Answer feedback</strong><span>Add measurable project outcomes and explain your design tradeoffs.</span></div>
        </div>
      </div>
    </section>

    <section>
      <div class="wrap">
        <div class="section-head"><div class="eyebrow">Why AI Interviewer</div><h2>Practice should feel specific.</h2></div>
        <div class="why-grid">
          <article class="why-card"><h3>Context over generic prompts</h3><p>Interview practice can use the role and candidate profile rather than a one-size-fits-all script.</p></article>
          <article class="why-card"><h3>Feedback over a single score</h3><p>Understand what was strong, what needs evidence, and what to practice next.</p></article>
          <article class="why-card"><h3>Repetition over guesswork</h3><p>Run focused sessions around the same weak areas until answers become clearer.</p></article>
          <article class="why-card"><h3>Progress over pressure</h3><p>Use a private practice environment before a higher-stakes conversation.</p></article>
        </div>
      </div>
    </section>

    <section>
      <div class="wrap">
        <div class="section-head"><div class="eyebrow">Who it is for</div><h2>For the next conversation.</h2></div>
        <div class="audience-grid">
          <article class="audience-card"><h3>Students</h3><p>Practice internship and entry-level interview structures.</p></article>
          <article class="audience-card"><h3>Fresh graduates</h3><p>Turn academic projects and coursework into interview evidence.</p></article>
          <article class="audience-card"><h3>Job seekers</h3><p>Prepare around an exact target role and experience level.</p></article>
          <article class="audience-card"><h3>Career switchers</h3><p>Build clearer narratives for transferable skills and motivation.</p></article>
        </div>
      </div>
    </section>

    <section id="faq">
      <div class="wrap">
        <div class="section-head"><div class="eyebrow">FAQ</div><h2>Common questions.</h2></div>
        <div class="faq">
          <details><summary>Does AI Interviewer replace a real interviewer?</summary><p>No. It is a practice tool for preparation and feedback, not a hiring decision or a substitute for professional coaching.</p></details>
          <details><summary>Can it ask about my resume?</summary><p>The intended workflow uses resume and role context to personalize interview prompts.</p></details>
          <details><summary>Which resume formats are supported?</summary><p>The application supports PDF and DOCX resume uploads.</p></details>
          <details><summary>Is text interview available?</summary><p>Yes. Text Interview is available as a conversation-based interview mode.</p></details>
          <details><summary>Is video interview available?</summary><p>Video Interview is available through the configured Beyond Presence avatar integration.</p></details>
          <details><summary>Are example landing-page scores real results?</summary><p>No. The scorecard preview is illustrative and is not connected to interview scoring.</p></details>
        </div>
      </div>
    </section>

    <section class="cta">
      <div class="wrap cta-box">
        <h2>Make the next answer clearer.</h2>
        <a class="btn btn-accent app-route" href="/dashboard?demo=1" target="_blank" rel="noopener">Try Demo →</a>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <div class="footer-grid">
        <div><div class="brand"><span class="brand-mark">AI</span><span>AI Interviewer</span></div><p>Practice with context.</p></div>
        <div><h4>Product</h4><a href="#features">Features</a><a href="#how">How it works</a><a href="#scorecard">Scorecard</a></div>
        <div><h4>Resources</h4><a href="#faq">FAQ</a><a href="#top">About</a></div>
        <div><h4>Account</h4><a class="app-route" href="/login" target="_blank" rel="noopener">Login</a><a class="app-route" href="/signup" target="_blank" rel="noopener">Sign up</a><a class="app-route" href="/dashboard?demo=1" target="_blank" rel="noopener">Try Demo</a></div>
      </div>
      <div class="copyright"><span>© 2026 AI Interviewer</span><span>Practice responsibly.</span></div>
    </div>
  </footer>
</div>
<script>
(function(){{
  const root=document.documentElement;
  const queryTheme=new URLSearchParams(window.location.search).get('theme');
  const saved=localStorage.getItem('ai-interviewer-theme');
  const selected=queryTheme === 'dark' || queryTheme === 'light'
    ? queryTheme
    : (saved || 'light');
  root.setAttribute('data-theme',selected);
  try {{ localStorage.setItem('ai-interviewer-theme',selected); }} catch(e) {{}}
  document.getElementById('theme-toggle').addEventListener('click',function(){{
    const next=root.getAttribute('data-theme')==='dark' ? 'light' : 'dark';
    root.setAttribute('data-theme',next); localStorage.setItem('ai-interviewer-theme',next);
  }});
  document.querySelectorAll('.app-route').forEach(function(link){{
    link.addEventListener('click',function(event){{
      event.preventDefault();
      const origin = window.location.origin;
      const destination = new URL(link.getAttribute('href'), origin);
      destination.searchParams.set('theme', root.getAttribute('data-theme') || 'light');
      if(destination.searchParams.get('demo') === '1') {{
        destination.searchParams.set('entry', String(Date.now()));
      }}
      window.location.assign(destination.href);
    }});
  }});
}})();
</script>
</body>
</html>"""
