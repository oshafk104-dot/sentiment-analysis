import { useEffect, useState } from "react";
import {
  ArrowDown, ArrowRight, ArrowUpRight, AudioLines, Braces, Check, ChevronRight,
  CircleHelp, Clock3, FileStack, Film, Gauge, Layers3, Menu, MessageSquareText,
  ScanText, Sparkles, X,
} from "lucide-react";
import "../styles/landing.css";

const features = [
  { icon: ScanText, title: "Instant sentiment analysis", body: "Get a clear reading of a movie review in a moment, with the original text always in view.", href: "/predict", action: "Analyze a review" },
  { icon: AudioLines, title: "Three outcomes", body: "See positive or negative predictions, with a neutral label when the model score falls near its decision threshold.", href: "/predict", action: "Analyze a review" },
  { icon: Gauge, title: "Confidence scores", body: "Review the model confidence alongside its prediction to understand how strongly it leans.", href: "/predict", action: "Analyze a review" },
  { icon: FileStack, title: "Batch analysis", body: "Analyze a set of reviews together and export the results as a CSV file.", href: "/predict/batch", action: "Open batch analysis" },
  { icon: Clock3, title: "Recent work", body: "Revisit completed predictions saved locally in this browser on this device.", href: "/predict/history", action: "View analysis history" },
];

const stack = ["Python", "Scikit-learn", "TF-IDF", "Logistic Regression", "FastAPI", "React", "TypeScript", "Vite"];

export function LandingPage() {
  const [menuOpen, setMenuOpen] = useState(false);
  useEffect(() => {
    const items = document.querySelectorAll<HTMLElement>(".landing-reveal, .example-meter");
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      items.forEach((item) => item.classList.add("is-visible"));
      return;
    }
    const observer = new IntersectionObserver((entries) => entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      }
    }), { threshold: 0.12 });
    items.forEach((item) => observer.observe(item));
    return () => observer.disconnect();
  }, []);

  const closeMenu = () => setMenuOpen(false);
  return (
    <div className="landing-page">
      <header className="landing-nav">
        <a className="landing-brand" href="#top" onClick={closeMenu} aria-label="SentimentAI home">
          <span className="landing-brand-icon"><Sparkles size={17} strokeWidth={2.4} /></span>
          <span>sentiment<span className="brand-ai">ai</span></span>
        </a>
        <button className="landing-menu-toggle" aria-label={menuOpen ? "Close navigation" : "Open navigation"} aria-expanded={menuOpen} onClick={() => setMenuOpen(!menuOpen)}>
          {menuOpen ? <X /> : <Menu />}
        </button>
        <nav className={menuOpen ? "landing-links open" : "landing-links"} aria-label="Main navigation">
          <a href="#features" onClick={closeMenu}>Features</a>
          <a href="#how-it-works" onClick={closeMenu}>How it works</a>
          <a href="#technology" onClick={closeMenu}>Technology</a>
          <a href="#about" onClick={closeMenu}>About</a>
          <a className="nav-cta" href="/predict" onClick={closeMenu}>Analyze a review <ArrowUpRight size={15} /></a>
        </nav>
      </header>

      <main>
        <section className="landing-hero" id="top">
          <div className="hero-glow" aria-hidden="true" />
          <div className="hero-copy">
          <h1><span className="hero-line hero-line-first">Understand the sentiment</span><span className="hero-line hero-line-second">behind every review.</span></h1>
            <p>Turn movie reviews into meaningful insights with machine-learning-powered sentiment analysis.</p>
            <div className="hero-actions">
              <a className="button-primary" href="/predict">Analyze a review <ArrowRight size={17} /></a>
              <a className="button-quiet" href="#how-it-works">Explore how it works <ArrowDown size={15} /></a>
            </div>
          </div>

          <div className="analysis-stage" aria-label="Illustration of a movie review being analyzed">
            <div className="stage-orbit orbit-one" /><div className="stage-orbit orbit-two" />
            <div className="review-float review-float-left"><span className="float-mark">“</span><span>Beautifully told,<br />impossible to forget.</span><i className="tiny-positive" /></div>
            <div className="review-float review-float-right"><span className="float-mark">“</span><span>It never quite<br />finds its rhythm.</span><i className="tiny-negative" /></div>
            <div className="analysis-window">
              <div className="window-top"><span className="window-dots"><i /><i /><i /></span><span>SAMPLE ANALYSIS</span><span className="window-status"><span /> ILLUSTRATIVE</span></div>
              <div className="window-body">
                <div className="window-label"><Film size={13} /> ILLUSTRATIVE REVIEW</div>
                <blockquote>“A quietly brilliant film with performances that stay with you long after the credits.”</blockquote>
                <div className="highlight-row"><span>quietly brilliant</span><span>stay with you</span><span>long after</span></div>
                <div className="window-rule" />
                <div className="result-row"><div className="result-icon"><Sparkles size={17} /></div><div className="result-copy"><small>SENTIMENT DETECTED</small><strong>Positive</strong></div><div className="result-confidence"><strong>0.91</strong><small>confidence</small></div></div>
                <div className="confidence-track"><span /></div>
                <div className="window-foot"><span><Check size={12} /> Text processed</span><span>TF-IDF <i>·</i> Logistic Regression</span></div>
              </div>
            </div>
            <div className="stage-caption"><span>01</span> FROM WORDS TO MEANING <span className="caption-line" /></div>
          </div>
          <a className="hero-scroll" href="#features"><span>SCROLL TO EXPLORE</span><span className="scroll-line" /></a>
        </section>

        <section className="feature-section section-wrap" id="features">
          <div className="section-heading landing-reveal"><div><h2>What you can do with SentimentAI</h2></div><p>One review or a whole collection. SentimentAI helps you make sense of the language behind the reaction.</p></div>
          <div className="feature-grid">
            {features.map(({ icon: Icon, title, body, href, action }) => <a className="feature-card landing-reveal" href={href} key={title}>
              <div className="feature-card-top"><span className="feature-icon"><Icon size={23} strokeWidth={1.7} /></span></div>
              <h3>{title}</h3><p>{body}</p><span className="feature-link">{action} <ArrowUpRight size={17} aria-hidden="true" /></span>
            </a>)}
          </div>
        </section>

        <section className="process-section" id="how-it-works">
          <div className="section-wrap process-inner">
            <div className="process-intro landing-reveal"><span className="section-kicker">Behind the read</span><h2>A thoughtful process.<br /><em>A simple result.</em></h2><p>Every prediction follows the same clear path, from the words you enter to the sentiment returned by the model.</p><a href="/predict" className="text-link">Try it with a review <ChevronRight size={16} /></a></div>
            <div className="process-steps">
              <article className="process-step landing-reveal"><div className="step-index">01 <span /><MessageSquareText size={17} /></div><div><h3>Start with the review</h3><p>Enter a movie review, or add several for batch analysis.</p></div><div className="step-mini step-quote">“A world I didn’t want to leave.”</div></article>
              <article className="process-step landing-reveal"><div className="step-index">02 <span /><Braces size={17} /></div><div><h3>Turn language into signals</h3><p>TF-IDF transforms the text into features the model can work with.</p></div><div className="step-mini tfidf-mini"><i>the</i><b>0.08</b><i>story</i><b>0.64</b><i>moving</i><b>0.92</b></div></article>
              <article className="process-step landing-reveal"><div className="step-index">03 <span /><Layers3 size={17} /></div><div><h3>Let the model weigh in</h3><p>A Logistic Regression model evaluates the transformed review.</p></div><div className="step-mini model-mini"><span /><span /><span /><span /><span /></div></article>
              <article className="process-step landing-reveal"><div className="step-index">04 <span /><Sparkles size={17} /></div><div><h3>See the result</h3><p>Get a positive or negative prediction, confidence, and a threshold-based neutral label when the score is near the boundary.</p></div><div className="step-mini final-mini"><span>POSITIVE</span><b>0.91</b></div></article>
            </div>
          </div>
        </section>

        <section className="technology-section section-wrap" id="technology">
          <div className="technology-copy landing-reveal"><span className="section-kicker">The craft behind it</span><h2>Built with tools<br /><em>made for the work.</em></h2><p>A focused stack brings together dependable text processing, a classic machine-learning approach, and a clean web experience.</p></div>
          <div className="stack-panel landing-reveal"><div className="stack-panel-head"><span>THE SENTIMENTAI STACK</span><span className="stack-mark"><Sparkles size={14} /></span></div><div className="stack-grid">{stack.map((item, index) => <div className="stack-item" key={item}><span className={`stack-symbol stack-symbol-${index}`}>{index === 0 ? "Py" : index === 1 ? "sk" : index === 2 ? "tf" : index === 3 ? "lr" : index === 4 ? "Fa" : index === 5 ? "⚛" : index === 6 ? "TS" : "V"}</span><span>{item}</span><ArrowUpRight size={13} /></div>)}</div><div className="stack-panel-foot"><span><i /> APPLICATION PIPELINE</span><span>END TO END <ArrowRight size={13} /></span></div></div>
        </section>

        <section className="about-strip section-wrap" id="about"><div className="about-symbol"><CircleHelp size={21} /></div><div><span className="section-kicker">Made for movie reviews</span><h2>A practical lens on how a story lands.</h2><p>SentimentAI is a movie-review sentiment analysis app. It makes the model’s output easy to explore while keeping its method visible.</p></div><a href="/predict" className="about-link">See it in action <ArrowUpRight size={16} /></a></section>

        <section className="final-cta section-wrap landing-reveal"><div className="cta-ambient" /><div className="cta-copy"><h2>Try it with your own review</h2><p>Paste a movie review to see its sentiment, score and confidence.</p><a className="button-primary" href="/predict">Start analyzing reviews <ArrowRight size={19} /></a></div><div className="example-meter" aria-label="Example review and sentiment meter"><div className="example-label">Example</div><blockquote>“The story had bright moments, but uneven pacing made it hard to stay invested.”</blockquote><div className="meter-track"><span className="meter-segment negative" /><span className="meter-segment neutral" /><span className="meter-segment positive" /><span className="meter-marker" /></div><div className="meter-labels"><div><strong>Negative</strong><span>Below 0.40</span></div><div><strong>Neutral</strong><span>0.40 to 0.60</span></div><div><strong>Positive</strong><span>Above 0.60</span></div></div><div className="example-verdict"><span>Example verdict</span><strong>Neutral</strong></div></div></section>
      </main>
      <footer className="landing-footer"><a className="landing-brand" href="#top"><span className="landing-brand-icon"><Sparkles size={16} /></span><span>sentiment<span className="brand-ai">ai</span></span></a><span>Thoughtful analysis for the stories we watch.</span><a href="#top" className="back-top">BACK TO TOP <ArrowUpRight size={14} /></a></footer>
    </div>
  );
}
