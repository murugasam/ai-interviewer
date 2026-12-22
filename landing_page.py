from pathlib import Path


def render_landing() -> str:
    css = (Path(__file__).parent / "landing.css").read_text(encoding="utf-8")
    return f"""<style>{css}</style>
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
        <a class="mobile-auth app-route" href="/login">Login</a>
        <a class="mobile-auth app-route" href="/signup">Sign up</a>
      </div>
      <div class="nav-actions">
        <a class="btn btn-outline app-route" href="/login">Login</a>
        <a class="btn btn-primary app-route" href="/signup">Sign up</a>
        <a class="btn btn-accent app-route" href="/dashboard?demo=1">Try Demo</a>
        <a class="nav-github-link" href="https://github.com/murugasam" target="_blank" rel="noopener noreferrer" aria-label="GitHub profile" title="GitHub">
          <img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgd2lkdGg9IjI0IiBoZWlnaHQ9IjI0Ij48cGF0aCBmaWxsPSIjMTExODI3IiBkPSJNMTIgLjI5N2MtNi42MyAwLTEyIDUuMzczLTEyIDEyIDAgNS4zMDMgMy40MzggOS44IDguMjA1IDExLjM4NS42LjExMy44Mi0uMjU4LjgyLS41NzcgMC0uMjg1LS4wMS0xLjA0LS4wMTUtMi4wNC0zLjMzOC43MjQtNC4wNDItMS42MS00LjA0Mi0xLjYxQzQuNDIyIDE4LjA3IDMuNjMzIDE3LjcgMy42MzMgMTcuN2MtMS4wODctLjc0NC4wODQtLjcyOS4wODQtLjcyOSAxLjIwNS4wODQgMS44MzggMS4yMzYgMS44MzggMS4yMzYgMS4wNyAxLjgzNSAyLjgwOSAxLjMwNSAzLjQ5NS45OTguMTA4LS43NzYuNDE3LTEuMzA1Ljc2LTEuNjA1LTIuNjY1LS4zLTUuNDY2LTEuMzMyLTUuNDY2LTUuOTMgMC0xLjMxLjQ2NS0yLjM4IDEuMjM1LTMuMjItLjEzNS0uMzAzLS41NC0xLjUyMy4xMDUtMy4xNzYgMCAwIDEuMDA1LS4zMjIgMy4zIDEuMjMuOTYtLjI2NyAxLjk4LS4zOTkgMy0uNDA1IDEuMDIuMDA2IDIuMDQuMTM4IDMgLjQwNSAyLjI4LTEuNTUyIDMuMjg1LTEuMjMgMy4yODUtMS4yMy42NDUgMS42NTMuMjQgMi44NzMuMTIgMy4xNzYuNzY1Ljg0IDEuMjMgMS45MSAxLjIzIDMuMjIgMCA0LjYxLTIuODA1IDUuNjI1LTUuNDc1IDUuOTIuNDIuMzYuODEgMS4wOTYuODEgMi4yMiAwIDEuNjA2LS4wMTUgMi44OTYtLjAxNSAzLjI4NiAwIC4zMTUuMjEuNjkuODI1LjU3QzIwLjU2NSAyMi4wOTIgMjQgMTcuNTkyIDI0IDEyLjI5N2MwLTYuNjI3LTUuMzczLTEyLTEyLTEyIi8+PC9zdmc+" alt="GitHub" width="22" height="22" />
        </a>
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
            <a class="btn btn-accent app-route" href="/dashboard?demo=1">Try Demo →</a>
            <a class="btn btn-primary app-route" href="/login">Login</a>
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
        <a class="btn btn-accent app-route" href="/dashboard?demo=1">Try Demo →</a>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap">
      <div class="footer-grid">
        <div><div class="brand"><span class="brand-mark">AI</span><span>AI Interviewer</span></div><p>Practice with context.</p></div>
        <div><h4>Product</h4><a href="#features">Features</a><a href="#how">How it works</a><a href="#scorecard">Scorecard</a></div>
        <div><h4>Resources</h4><a href="#faq">FAQ</a><a href="#top">About</a></div>
        <div><h4>Account</h4><a class="app-route" href="/login">Login</a><a class="app-route" href="/signup">Sign up</a><a class="app-route" href="/dashboard?demo=1">Try Demo</a></div>
      </div>
      <div class="copyright">
        <div class="footer-social-links">
          <a href="https://github.com/murugasam/ai-interviewer" target="_blank" rel="noopener noreferrer">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>
            <span>GitHub</span>
          </a>
          <span class="footer-sep">·</span>
          <a href="https://murugasam.github.io/Portfolio/" target="_blank" rel="noopener noreferrer">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>
            <span>Portfolio</span>
          </a>
        </div>
        <div class="footer-copy-text">© 2026 AI Interviewer · Practice responsibly.</div>
      </div>
    </div>
  </footer>
</div>
<script>
(function(){{
  document.querySelectorAll('#landing .app-route').forEach(function(link){{
    link.addEventListener('click',function(event){{
      event.preventDefault();
      const destination = new URL(link.getAttribute('href'), window.location.origin);
      if(destination.searchParams.get('demo') === '1') {{
        destination.searchParams.set('entry', String(Date.now()));
      }}
      window.location.assign(destination.href);
    }});
  }});
}})();
</script>"""
