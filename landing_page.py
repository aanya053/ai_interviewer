"""Public landing page for the InterviewAI practice application."""

import streamlit as st


_LANDING_STYLES = """
<style>
[data-testid="stAppViewContainer"]:has(.st-key-landing_page) [data-testid="stSidebar"],
[data-testid="stAppViewContainer"]:has(.st-key-landing_page) [data-testid="stSidebarCollapsedControl"] {
    display: none;
}
[data-testid="stMainBlockContainer"]:has(.st-key-landing_page) {
    max-width: 1240px;
}
.st-key-landing_page {
    --navy: #10233f;
    --blue: #2457d6;
    --blue-dark: #1948bd;
    --ink: #203047;
    --muted: #607087;
    --line: #e3eaf3;
    color: var(--ink);
    max-width: 1180px;
    margin: 0 auto;
}
.st-key-landing_page .lp-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    min-height: 58px;
}
.st-key-landing_page .lp-brand {
    color: var(--navy);
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-size: 19px;
    font-weight: 750;
    text-decoration: none;
    letter-spacing: -0.035em;
}
.st-key-landing_page .lp-brand-mark {
    display: grid;
    place-items: center;
    width: 34px;
    height: 34px;
    border-radius: 9px;
    background: var(--blue);
    color: #fff;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: -0.04em;
}
.st-key-landing_page .lp-nav-links {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: clamp(14px, 2.4vw, 32px);
}
.st-key-landing_page .lp-nav-links a,
.st-key-landing_page .lp-footer-links a {
    color: #52647a;
    font-size: 14px;
    font-weight: 550;
    text-decoration: none;
    transition: color 140ms ease;
}
.st-key-landing_page .lp-nav-links a:hover,
.st-key-landing_page .lp-footer-links a:hover {
    color: var(--blue);
}
.st-key-landing_page a:focus-visible,
.st-key-landing_page button:focus-visible {
    outline: 3px solid #8bb5ff !important;
    outline-offset: 3px;
}
.st-key-landing_page .stButton > button {
    min-height: 44px;
    border-radius: 9px;
    font-weight: 650;
    transition: background 140ms ease, box-shadow 140ms ease, transform 140ms ease;
}
.st-key-landing_page .stButton > button[kind="primary"] {
    color: #fff;
    background: var(--blue);
    border: 1px solid var(--blue);
    box-shadow: 0 5px 13px rgba(36, 87, 214, 0.17);
}
.st-key-landing_page .stButton > button[kind="primary"]:hover {
    color: #fff;
    background: var(--blue-dark);
    border-color: var(--blue-dark);
    box-shadow: 0 8px 18px rgba(36, 87, 214, 0.23);
    transform: translateY(-1px);
}
.st-key-landing_page .lp-hero {
    align-items: center;
    padding: clamp(46px, 7vw, 88px) 0 56px;
}
.st-key-landing_page .lp-eyebrow,
.st-key-landing_page .lp-kicker {
    color: var(--blue);
    font-size: 11px;
    font-weight: 750;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.st-key-landing_page .lp-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 11px;
    border: 1px solid #d8e6ff;
    border-radius: 999px;
    background: #f5f8ff;
}
.st-key-landing_page .lp-eyebrow-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--blue);
}
.st-key-landing_page .lp-hero h1 {
    max-width: 690px;
    margin: 22px 0 18px;
    color: var(--navy);
    font-size: clamp(38px, 5.2vw, 62px);
    font-weight: 760;
    letter-spacing: -0.055em;
    line-height: 1.07;
}
.st-key-landing_page .lp-hero h1 span {
    color: var(--blue);
}
.st-key-landing_page .lp-hero-copy {
    max-width: 570px;
    margin: 0 0 26px;
    color: var(--muted);
    font-size: clamp(16px, 1.6vw, 18px);
    line-height: 1.7;
}
.st-key-landing_page .lp-secondary-link {
    display: inline-flex;
    min-height: 44px;
    align-items: center;
    justify-content: center;
    padding: 0 12px;
    color: var(--navy);
    font-size: 14px;
    font-weight: 650;
    text-decoration: none;
}
.st-key-landing_page .lp-secondary-link:hover {
    color: var(--blue);
}
.st-key-landing_page .lp-preview {
    position: relative;
    overflow: hidden;
    padding: clamp(20px, 3vw, 30px);
    border: 1px solid #e1e9f4;
    border-radius: 16px;
    background: linear-gradient(145deg, #fff 20%, #f5f8ff 100%);
    box-shadow: 0 22px 55px rgba(24, 49, 84, 0.12);
}
.st-key-landing_page .lp-preview:before {
    position: absolute;
    top: -72px;
    right: -66px;
    width: 170px;
    height: 170px;
    border-radius: 50%;
    background: rgba(36, 87, 214, 0.07);
    content: "";
}
.st-key-landing_page .lp-preview-head,
.st-key-landing_page .lp-score-row,
.st-key-landing_page .lp-meter-label {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}
.st-key-landing_page .lp-preview-head {
    position: relative;
    margin-bottom: 22px;
}
.st-key-landing_page .lp-preview h2 {
    margin: 5px 0 0;
    color: var(--navy);
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.025em;
}
.st-key-landing_page .lp-sample-label {
    padding: 6px 9px;
    border: 1px solid #dbe7fb;
    border-radius: 6px;
    background: #f3f7ff;
    color: #536b91;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.06em;
    white-space: nowrap;
}
.st-key-landing_page .lp-overall {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    padding: 17px 0;
    border-top: 1px solid var(--line);
    border-bottom: 1px solid var(--line);
}
.st-key-landing_page .lp-overall span {
    color: #52647a;
    font-size: 13px;
    font-weight: 600;
}
.st-key-landing_page .lp-overall strong {
    color: var(--navy);
    font-size: 32px;
    letter-spacing: -0.05em;
}
.st-key-landing_page .lp-overall small {
    color: #7b8ba0;
    font-size: 13px;
    font-weight: 550;
    letter-spacing: 0;
}
.st-key-landing_page .lp-meter-list {
    display: grid;
    gap: 16px;
    padding: 19px 0;
}
.st-key-landing_page .lp-meter-label {
    margin-bottom: 7px;
    color: #42536a;
    font-size: 12px;
}
.st-key-landing_page .lp-meter-label strong {
    color: var(--navy);
}
.st-key-landing_page .lp-meter-track {
    height: 7px;
    overflow: hidden;
    border-radius: 999px;
    background: #e7edf5;
}
.st-key-landing_page .lp-meter-fill {
    height: 100%;
    border-radius: inherit;
    background: linear-gradient(90deg, #4f7cec, #2457d6);
}
.st-key-landing_page .lp-preview-note {
    padding: 13px 14px;
    border: 1px solid #dce8f9;
    border-radius: 9px;
    background: #f1f6ff;
    color: #445a78;
    font-size: 12px;
    line-height: 1.55;
}
.st-key-landing_page .lp-preview-note strong {
    display: block;
    margin-bottom: 3px;
    color: var(--navy);
}
.st-key-landing_page .lp-trust {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 12px;
    padding: 20px 22px;
    border: 1px solid #e5ebf3;
    border-radius: 12px;
    background: #fff;
    box-shadow: 0 8px 24px rgba(21, 43, 73, 0.045);
}
.st-key-landing_page .lp-trust-item {
    display: flex;
    align-items: center;
    gap: 10px;
    color: #344861;
    font-size: 13px;
    font-weight: 620;
}
.st-key-landing_page .lp-check {
    display: grid;
    flex: 0 0 25px;
    height: 25px;
    place-items: center;
    border-radius: 7px;
    background: #edf4ff;
    color: var(--blue);
    font-size: 14px;
    font-weight: 800;
}
.st-key-landing_page .lp-section {
    padding: clamp(54px, 7vw, 82px) 0 10px;
    scroll-margin-top: 24px;
}
.st-key-landing_page .lp-section-heading {
    max-width: 650px;
    margin: 0 auto 30px;
    text-align: center;
}
.st-key-landing_page .lp-section-heading h2 {
    margin: 10px 0 10px;
    color: var(--navy);
    font-size: clamp(27px, 3.2vw, 38px);
    font-weight: 740;
    letter-spacing: -0.045em;
    line-height: 1.18;
}
.st-key-landing_page .lp-section-heading p {
    margin: 0;
    color: var(--muted);
    font-size: 15px;
    line-height: 1.7;
}
.st-key-landing_page .lp-steps {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
}
.st-key-landing_page .lp-step,
.st-key-landing_page .lp-feature,
.st-key-landing_page .lp-mode-card {
    border: 1px solid var(--line);
    border-radius: 12px;
    background: #fff;
}
.st-key-landing_page .lp-step {
    min-height: 166px;
    padding: 19px;
}
.st-key-landing_page .lp-step-number {
    display: inline-grid;
    width: 32px;
    height: 32px;
    place-items: center;
    border-radius: 8px;
    background: #edf4ff;
    color: var(--blue);
    font-size: 12px;
    font-weight: 750;
}
.st-key-landing_page .lp-step h3,
.st-key-landing_page .lp-feature h3,
.st-key-landing_page .lp-mode-card h3 {
    margin: 15px 0 7px;
    color: var(--navy);
    font-size: 15px;
    font-weight: 700;
    letter-spacing: -0.02em;
}
.st-key-landing_page .lp-step p,
.st-key-landing_page .lp-feature p,
.st-key-landing_page .lp-mode-card p {
    margin: 0;
    color: var(--muted);
    font-size: 13px;
    line-height: 1.65;
}
.st-key-landing_page .lp-features {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
}
.st-key-landing_page .lp-feature {
    min-height: 156px;
    padding: 20px;
    transition: border-color 140ms ease, box-shadow 140ms ease, transform 140ms ease;
}
.st-key-landing_page .lp-feature:hover,
.st-key-landing_page .lp-step:hover {
    border-color: #c9d9f6;
    box-shadow: 0 10px 25px rgba(21, 43, 73, 0.07);
    transform: translateY(-2px);
}
.st-key-landing_page .lp-feature h3 {
    margin-top: 0;
}
.st-key-landing_page .lp-feature-tag {
    display: inline-block;
    margin-bottom: 13px;
    color: #526982;
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 0.09em;
    text-transform: uppercase;
}
.st-key-landing_page .lp-modes {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 16px;
}
.st-key-landing_page .lp-mode-card {
    min-height: 220px;
    padding: 25px;
}
.st-key-landing_page .lp-mode-card.lp-mode-primary {
    border-color: #d3e2fb;
    background: linear-gradient(145deg, #f3f7ff, #fff 72%);
}
.st-key-landing_page .lp-mode-label {
    color: var(--blue);
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}
.st-key-landing_page .lp-mode-card h3 {
    margin-top: 12px;
    font-size: 20px;
}
.st-key-landing_page .lp-mode-card p {
    max-width: 440px;
    font-size: 14px;
}
.st-key-landing_page .lp-mode-note {
    margin-top: 15px !important;
    padding-top: 13px;
    border-top: 1px solid #e2eaf5;
    font-size: 12px !important;
}
.st-key-landing_page .lp-score-section {
    display: grid;
    grid-template-columns: 0.9fr 1.1fr;
    align-items: center;
    gap: clamp(24px, 5vw, 60px);
    padding: 50px clamp(22px, 5vw, 58px);
    border: 1px solid #dce8f8;
    border-radius: 16px;
    background: linear-gradient(125deg, #f2f7ff 0%, #fff 72%);
}
.st-key-landing_page .lp-score-copy h2 {
    margin: 10px 0 13px;
    color: var(--navy);
    font-size: clamp(27px, 3.2vw, 36px);
    font-weight: 740;
    letter-spacing: -0.045em;
    line-height: 1.18;
}
.st-key-landing_page .lp-score-copy p {
    margin: 0;
    color: var(--muted);
    font-size: 14px;
    line-height: 1.75;
}
.st-key-landing_page .lp-scorecard {
    padding: 21px;
    border: 1px solid #e2e9f2;
    border-radius: 12px;
    background: #fff;
    box-shadow: 0 14px 32px rgba(24, 49, 84, 0.08);
}
.st-key-landing_page .lp-scorecard-title {
    margin-bottom: 15px;
    color: #566a84;
    font-size: 11px;
    font-weight: 750;
    letter-spacing: 0.08em;
    text-transform: uppercase;
}
.st-key-landing_page .lp-score-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
}
.st-key-landing_page .lp-score-cell {
    padding: 12px;
    border: 1px solid #e9eef5;
    border-radius: 8px;
    background: #fbfcfe;
}
.st-key-landing_page .lp-score-cell span {
    display: block;
    color: #61728a;
    font-size: 11px;
}
.st-key-landing_page .lp-score-cell strong {
    display: block;
    margin-top: 5px;
    color: var(--navy);
    font-size: 20px;
    letter-spacing: -0.04em;
}
.st-key-landing_page .lp-improvement {
    margin-top: 11px;
    padding: 12px 13px;
    border-left: 3px solid #76a0ed;
    border-radius: 0 7px 7px 0;
    background: #f4f8ff;
    color: #4a5e79;
    font-size: 12px;
    line-height: 1.6;
}
.st-key-landing_page .lp-improvement strong {
    color: var(--navy);
}
.st-key-landing_page .st-key-landing_final_cta {
    margin-top: 68px;
    padding: clamp(34px, 5vw, 54px) 24px;
    border-radius: 14px;
    background: linear-gradient(115deg, #173b79 0%, #2457d6 100%);
    color: #fff;
    text-align: center;
}
.st-key-landing_page .lp-final-cta {
    margin: 0;
    padding: 0;
    background: transparent;
}
.st-key-landing_page .lp-final-cta h2 {
    margin: 0 0 10px;
    color: #fff;
    font-size: clamp(26px, 3.4vw, 38px);
    font-weight: 730;
    letter-spacing: -0.04em;
}
.st-key-landing_page .lp-final-cta p {
    margin: 0 auto 18px;
    color: #e4ecff;
    font-size: 14px;
    line-height: 1.6;
}
.st-key-landing_page .st-key-landing_final_cta .stButton > button[kind="primary"] {
    color: #173b79;
    background: #fff;
    border-color: #fff;
    box-shadow: none;
}
.st-key-landing_page .st-key-landing_final_cta .stButton > button[kind="primary"]:hover {
    color: #102c5e;
    background: #edf3ff;
    border-color: #edf3ff;
}
.st-key-landing_page .lp-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    padding: 27px 0 18px;
    color: #5d6e84;
    font-size: 12px;
}
.st-key-landing_page .lp-footer-brand {
    color: var(--navy);
    font-size: 14px;
    font-weight: 700;
}
.st-key-landing_page .lp-footer-links {
    display: flex;
    flex-wrap: wrap;
    gap: 18px;
}
.st-key-landing_page .lp-footer-links a {
    font-size: 12px;
}
@media (max-width: 900px) {
    .st-key-landing_page .lp-steps {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .st-key-landing_page .lp-trust {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}
@media (max-width: 680px) {
    .st-key-landing_page .lp-nav-links {
        display: none;
    }
    .st-key-landing_page .lp-hero {
        padding-top: 32px;
    }
    .st-key-landing_page .lp-features,
    .st-key-landing_page .lp-modes,
    .st-key-landing_page .lp-score-section {
        grid-template-columns: 1fr;
    }
    .st-key-landing_page .lp-score-section {
        padding: 28px 20px;
    }
    .st-key-landing_page .lp-footer {
        align-items: flex-start;
        flex-direction: column;
    }
}
@media (max-width: 430px) {
    .st-key-landing_page .lp-trust,
    .st-key-landing_page .lp-steps {
        grid-template-columns: 1fr;
    }
    .st-key-landing_page .lp-sample-label {
        font-size: 9px;
    }
}
</style>
"""


def render_landing_page(show_auth_options: bool = True) -> str | None:
    """Render the public home page and return the selected navigation action."""
    action = None

    with st.container(key="landing_page"):
        st.markdown(_LANDING_STYLES, unsafe_allow_html=True)

        if show_auth_options:
            brand_column, links_column, signin_column, action_column = st.columns(
                [1.2, 2.1, 0.75, 1.2]
            )
        else:
            brand_column, links_column, action_column = st.columns([1.25, 2.2, 1])

        with brand_column:
            st.markdown(
                """
                <a class="lp-brand" href="#home">
                    <span class="lp-brand-mark" aria-hidden="true">IA</span>
                    <span>InterviewAI</span>
                </a>
                """,
                unsafe_allow_html=True,
            )
        with links_column:
            st.markdown(
                """
                <nav class="lp-nav-links" aria-label="Main navigation">
                    <a href="#how-it-works">How it works</a>
                    <a href="#features">Features</a>
                    <a href="#practice-modes">Practice modes</a>
                </nav>
                """,
                unsafe_allow_html=True,
            )
        if show_auth_options:
            with signin_column:
                if st.button(
                    "Sign in",
                    key="landing_signin",
                    use_container_width=True,
                ):
                    action = "login"
        with action_column:
            if st.button(
                "Go to dashboard",
                key="landing_nav_dashboard",
                type="primary",
                use_container_width=True,
            ):
                action = "dashboard"

        hero_copy, hero_visual = st.columns([1.05, 0.95], gap="large")
        with hero_copy:
            st.markdown(
                """
                <section class="lp-hero" id="home">
                    <span class="lp-eyebrow">
                        <span class="lp-eyebrow-dot" aria-hidden="true"></span>
                        PREPARE WITH PURPOSE
                    </span>
                    <h1>Practice smarter.<br><span>Interview with confidence.</span></h1>
                    <p class="lp-hero-copy">
                        Turn your resume and target role into focused interview practice.
                        Work through relevant questions, explore follow-ups, and leave
                        with clear feedback on what to strengthen.
                    </p>
                </section>
                """,
                unsafe_allow_html=True,
            )
            if show_auth_options:
                primary_cta, demo_cta, secondary_cta = st.columns([1.2, 0.85, 1])
            else:
                primary_cta, secondary_cta = st.columns([1.15, 1])
                demo_cta = None
            with primary_cta:
                if st.button(
                    "Start your interview",
                    key="landing_hero_start",
                    type="primary",
                    use_container_width=True,
                ):
                    action = "dashboard"
            if demo_cta is not None:
                with demo_cta:
                    if st.button(
                        "Try Demo",
                        key="landing_try_demo",
                        use_container_width=True,
                    ):
                        action = "demo"
            with secondary_cta:
                st.markdown(
                    '<a class="lp-secondary-link" href="#how-it-works">'
                    "See how it works</a>",
                    unsafe_allow_html=True,
                )

        with hero_visual:
            st.markdown(
                """
                <aside class="lp-preview" aria-label="Illustrative scorecard preview">
                    <div class="lp-preview-head">
                        <div>
                            <span class="lp-kicker">VISUAL PREVIEW</span>
                            <h2>Interview scorecard</h2>
                        </div>
                        <span class="lp-sample-label">SAMPLE DATA</span>
                    </div>
                    <div class="lp-overall">
                        <span>Overall practice score</span>
                        <strong>84 <small>/ 100</small></strong>
                    </div>
                    <div class="lp-meter-list">
                        <div>
                            <div class="lp-meter-label"><span>Communication</span><strong>82</strong></div>
                            <div class="lp-meter-track"><div class="lp-meter-fill" style="width:82%"></div></div>
                        </div>
                        <div>
                            <div class="lp-meter-label"><span>Technical knowledge</span><strong>88</strong></div>
                            <div class="lp-meter-track"><div class="lp-meter-fill" style="width:88%"></div></div>
                        </div>
                        <div>
                            <div class="lp-meter-label"><span>Answer relevance</span><strong>79</strong></div>
                            <div class="lp-meter-track"><div class="lp-meter-fill" style="width:79%"></div></div>
                        </div>
                    </div>
                    <div class="lp-preview-note">
                        <strong>Area to strengthen</strong>
                        Add a specific example to make the impact of your answer clearer.
                    </div>
                </aside>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            """
            <div class="lp-trust" aria-label="Practice benefits">
                <div class="lp-trust-item"><span class="lp-check" aria-hidden="true">✓</span>Resume-aware questions</div>
                <div class="lp-trust-item"><span class="lp-check" aria-hidden="true">✓</span>Realistic AI practice</div>
                <div class="lp-trust-item"><span class="lp-check" aria-hidden="true">✓</span>Actionable feedback</div>
                <div class="lp-trust-item"><span class="lp-check" aria-hidden="true">✓</span>Text and configured video modes</div>
            </div>

            <section class="lp-section" id="how-it-works">
                <div class="lp-section-heading">
                    <span class="lp-kicker">A CLEAR PATH TO PRACTICE</span>
                    <h2>From your resume to your next strong answer</h2>
                    <p>A focused workflow helps you spend less time setting up and more time improving.</p>
                </div>
                <div class="lp-steps">
                    <article class="lp-step">
                        <span class="lp-step-number">01</span>
                        <h3>Share your role and resume</h3>
                        <p>Add your target job and upload a text-based PDF resume.</p>
                    </article>
                    <article class="lp-step">
                        <span class="lp-step-number">02</span>
                        <h3>Choose your focus</h3>
                        <p>Select text or configured video practice, then choose a question focus.</p>
                    </article>
                    <article class="lp-step">
                        <span class="lp-step-number">03</span>
                        <h3>Practice your answers</h3>
                        <p>Respond to role-relevant questions and contextual follow-ups.</p>
                    </article>
                    <article class="lp-step">
                        <span class="lp-step-number">04</span>
                        <h3>Review and improve</h3>
                        <p>Use your answer-based scorecard to identify strengths and next steps.</p>
                    </article>
                </div>
            </section>

            <section class="lp-section" id="features">
                <div class="lp-section-heading">
                    <span class="lp-kicker">BUILT FOR PRACTICAL PREPARATION</span>
                    <h2>Practice that stays focused on the role</h2>
                    <p>Tools for preparing thoughtfully, answering clearly, and learning from each attempt.</p>
                </div>
                <div class="lp-features">
                    <article class="lp-feature">
                        <span class="lp-feature-tag">01 · PERSONALIZED</span>
                        <h3>Resume-based questions</h3>
                        <p>Use your resume as context for questions connected to your experience and target role.</p>
                    </article>
                    <article class="lp-feature">
                        <span class="lp-feature-tag">02 · ROLE-RELEVANT</span>
                        <h3>Technical and behavioural practice</h3>
                        <p>Choose a focus that fits the kind of interview you want to prepare for.</p>
                    </article>
                    <article class="lp-feature">
                        <span class="lp-feature-tag">03 · RESPONSIVE</span>
                        <h3>Contextual follow-ups</h3>
                        <p>Explore follow-up questions that build on the answer you just gave.</p>
                    </article>
                    <article class="lp-feature">
                        <span class="lp-feature-tag">04 · CLEAR FEEDBACK</span>
                        <h3>Answer-based scorecard</h3>
                        <p>Review communication, technical knowledge, problem-solving, and relevance.</p>
                    </article>
                    <article class="lp-feature">
                        <span class="lp-feature-tag">05 · ACTIONABLE</span>
                        <h3>Areas to strengthen</h3>
                        <p>Turn weaknesses and improvement suggestions into concrete practice goals.</p>
                    </article>
                    <article class="lp-feature">
                        <span class="lp-feature-tag">06 · FLEXIBLE</span>
                        <h3>Text and video options</h3>
                        <p>Choose text practice or the configured Beyond Presence Managed Agent option.</p>
                    </article>
                </div>
            </section>

            <section class="lp-section" id="practice-modes">
                <div class="lp-section-heading">
                    <span class="lp-kicker">PRACTICE YOUR WAY</span>
                    <h2>Two ways to prepare</h2>
                    <p>Choose the format that fits your time, setup, and interview goals.</p>
                </div>
                <div class="lp-modes">
                    <article class="lp-mode-card">
                        <span class="lp-mode-label">FLEXIBLE AND FOCUSED</span>
                        <h3>Text interview</h3>
                        <p>Practice anywhere and take time to shape thoughtful answers. The existing text flow tracks responses, offers follow-ups, and produces a scorecard.</p>
                    </article>
                    <article class="lp-mode-card lp-mode-primary">
                        <span class="lp-mode-label">CONVERSATIONAL PRACTICE</span>
                        <h3>Video interview</h3>
                        <p>Open the configured Beyond Presence Managed Agent for a more conversational practice experience.</p>
                        <p class="lp-mode-note">Availability depends on your agent and browser setup. The Managed Agent conversation is separate from the app's text transcript and scorecard.</p>
                    </article>
                </div>
            </section>

            <section class="lp-section" aria-labelledby="scorecard-heading">
                <div class="lp-score-section">
                    <div class="lp-score-copy">
                        <span class="lp-kicker">FEEDBACK YOU CAN USE</span>
                        <h2 id="scorecard-heading">Know what to keep doing—and what to work on next.</h2>
                        <p>
                            After the interview, the existing application creates feedback
                            from your submitted answers, including an overall result,
                            category scores, strengths, weaknesses, and suggestions.
                        </p>
                    </div>
                    <div class="lp-scorecard" aria-label="Sample scorecard preview">
                        <div class="lp-scorecard-title">Illustrative preview · not a real result</div>
                        <div class="lp-score-grid">
                            <div class="lp-score-cell"><span>Communication</span><strong>82 / 100</strong></div>
                            <div class="lp-score-cell"><span>Technical knowledge</span><strong>88 / 100</strong></div>
                            <div class="lp-score-cell"><span>Problem-solving</span><strong>80 / 100</strong></div>
                            <div class="lp-score-cell"><span>Answer relevance</span><strong>79 / 100</strong></div>
                        </div>
                        <div class="lp-improvement"><strong>Suggested improvement</strong><br>Support key points with a concise example and measurable outcome.</div>
                    </div>
                </div>
            </section>

            """,
            unsafe_allow_html=True,
        )

        with st.container(key="landing_final_cta"):
            st.markdown(
                """
                <section class="lp-final-cta" aria-labelledby="final-cta-heading">
                    <h2 id="final-cta-heading">Your next interview starts with practice.</h2>
                    <p>Use your experience as a starting point. Build confidence one answer at a time.</p>
                </section>
                """,
                unsafe_allow_html=True,
            )
            final_cta_left, final_cta_button, final_cta_right = st.columns([1, 0.62, 1])
            with final_cta_button:
                if st.button(
                    "Go to dashboard",
                    key="landing_final_dashboard",
                    type="primary",
                    use_container_width=True,
                ):
                    action = "dashboard"

        st.markdown(
            """
            <footer class="lp-footer">
                <div>
                    <div class="lp-footer-brand">InterviewAI</div>
                    <div>Interview practice, built around your next step.</div>
                </div>
                <nav class="lp-footer-links" aria-label="Footer navigation">
                    <a href="#how-it-works">How it works</a>
                    <a href="#features">Features</a>
                    <a href="#practice-modes">Practice modes</a>
                </nav>
                <div>A practice tool, not a hiring assessment.</div>
            </footer>
            """,
            unsafe_allow_html=True,
        )

    return action
