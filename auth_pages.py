"""Blue-and-white login and account-creation screens."""

import sqlite3

import streamlit as st

from auth import (
    AccountAlreadyExistsError,
    AuthUser,
    authenticate_user,
    create_account,
)


_AUTH_STYLES = """
<style>
[data-testid="stMainBlockContainer"]:has(.st-key-auth_page) {
    max-width: 1080px;
}
.st-key-auth_page {
    max-width: 1010px;
    margin: 0 auto;
}
.st-key-auth_page .auth-brand {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    color: #10233f;
    font-size: 19px;
    font-weight: 750;
    letter-spacing: -0.035em;
}
.st-key-auth_page .auth-brand-mark {
    display: grid;
    width: 35px;
    height: 35px;
    place-items: center;
    border-radius: 9px;
    background: #2457d6;
    color: #fff;
    font-size: 13px;
    font-weight: 800;
}
.st-key-auth_page .auth-intro {
    padding: 48px 18px 30px 0;
}
.st-key-auth_page .auth-eyebrow {
    color: #2457d6;
    font-size: 11px;
    font-weight: 750;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.st-key-auth_page .auth-intro h1 {
    max-width: 520px;
    margin: 20px 0 15px;
    color: #10233f;
    font-size: clamp(36px, 4vw, 52px);
    font-weight: 750;
    letter-spacing: -0.05em;
    line-height: 1.08;
}
.st-key-auth_page .auth-intro p {
    max-width: 490px;
    color: #586b82;
    font-size: 16px;
    line-height: 1.75;
}
.st-key-auth_page .auth-points {
    display: grid;
    gap: 13px;
    margin-top: 25px;
    color: #344861;
    font-size: 14px;
    font-weight: 600;
}
.st-key-auth_page .auth-point {
    display: flex;
    align-items: center;
    gap: 10px;
}
.st-key-auth_page .auth-point-mark {
    display: grid;
    width: 24px;
    height: 24px;
    flex: 0 0 24px;
    place-items: center;
    border-radius: 7px;
    background: #edf4ff;
    color: #2457d6;
    font-size: 13px;
}
.st-key-auth_page .st-key-auth_card {
    padding: clamp(22px, 4vw, 36px);
    border: 1px solid #e1e9f4;
    border-radius: 15px;
    background: #fff;
    box-shadow: 0 18px 45px rgba(24, 49, 84, 0.09);
}
.st-key-auth_page .auth-card-heading h2 {
    margin: 0 0 7px;
    color: #10233f;
    font-size: 25px;
    font-weight: 730;
    letter-spacing: -0.035em;
}
.st-key-auth_page .auth-card-heading p {
    margin: 0 0 21px;
    color: #607087;
    font-size: 14px;
    line-height: 1.6;
}
.st-key-auth_page [data-testid="stTextInput"] input {
    min-height: 44px;
    border-color: #d7e0ec;
    border-radius: 8px;
}
.st-key-auth_page [data-testid="stTextInput"] input:focus {
    border-color: #2457d6;
    box-shadow: 0 0 0 2px rgba(36, 87, 214, 0.12);
}
.st-key-auth_page .stButton > button,
.st-key-auth_page [data-testid="stFormSubmitButton"] button {
    min-height: 44px;
    border-radius: 8px;
    font-weight: 650;
}
.st-key-auth_page .stButton > button[kind="primary"],
.st-key-auth_page [data-testid="stFormSubmitButton"] button[kind="primary"] {
    color: #fff;
    background: #2457d6;
    border-color: #2457d6;
}
.st-key-auth_page .stButton > button[kind="primary"]:hover,
.st-key-auth_page [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
    color: #fff;
    background: #1948bd;
    border-color: #1948bd;
}
.st-key-auth_page a:focus-visible,
.st-key-auth_page button:focus-visible,
.st-key-auth_page input:focus-visible {
    outline: 3px solid #8bb5ff;
    outline-offset: 2px;
}
.st-key-auth_page .auth-back {
    color: #536780;
    font-size: 13px;
}
@media (max-width: 700px) {
    .st-key-auth_page .auth-intro {
        padding: 20px 0 8px;
    }
}
</style>
"""


def _render_auth_intro() -> None:
    st.markdown(
        """
        <div class="auth-brand">
            <span class="auth-brand-mark" aria-hidden="true">IA</span>
            <span>InterviewAI</span>
        </div>
        <section class="auth-intro">
            <span class="auth-eyebrow">PRACTICE WITH PURPOSE</span>
            <h1>Make every practice session count.</h1>
            <p>
                Sign in to keep your interview practice connected to your account.
                Your resume-based questions, submitted answers, and scorecards stay
                in the existing InterviewAI workflow.
            </p>
            <div class="auth-points">
                <div class="auth-point"><span class="auth-point-mark" aria-hidden="true">✓</span>Role-focused practice</div>
                <div class="auth-point"><span class="auth-point-mark" aria-hidden="true">✓</span>Progress saved to your account</div>
                <div class="auth-point"><span class="auth-point-mark" aria-hidden="true">✓</span>Try the demo without an account</div>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_login_page() -> tuple[str | None, AuthUser | None]:
    action = None
    user = None

    with st.container(key="auth_page"):
        st.markdown(_AUTH_STYLES, unsafe_allow_html=True)
        intro_column, form_column = st.columns([1.05, 0.95], gap="large")
        with intro_column:
            _render_auth_intro()

        with form_column:
            with st.container(key="auth_card"):
                st.markdown(
                    """
                    <div class="auth-card-heading">
                        <h2>Welcome back</h2>
                        <p>Sign in with the email and password for your account.</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.form("account_login_form"):
                    email = st.text_input(
                        "Email address",
                        max_chars=254,
                    )
                    password = st.text_input(
                        "Password",
                        type="password",
                        max_chars=128,
                    )
                    submitted = st.form_submit_button(
                        "Log in",
                        type="primary",
                        use_container_width=True,
                    )
                if submitted:
                    try:
                        user = authenticate_user(email, password)
                    except sqlite3.Error:
                        st.error("Sign-in is temporarily unavailable. Please try again.")
                    else:
                        if user is None:
                            st.error("Email or password is incorrect.")
                        else:
                            action = "authenticated"

                st.caption("New to InterviewAI?")
                signup_column, demo_column = st.columns(2)
                with signup_column:
                    if st.button(
                        "Create account",
                        key="login_create_account",
                        use_container_width=True,
                    ):
                        action = "signup"
                with demo_column:
                    if st.button(
                        "Try Demo",
                        key="login_try_demo",
                        type="primary",
                        use_container_width=True,
                    ):
                        action = "demo"
                if st.button("Back to home", key="login_back_home"):
                    action = "landing"

    return action, user


def render_signup_page() -> tuple[str | None, AuthUser | None]:
    action = None
    user = None

    with st.container(key="auth_page"):
        st.markdown(_AUTH_STYLES, unsafe_allow_html=True)
        intro_column, form_column = st.columns([1.05, 0.95], gap="large")
        with intro_column:
            _render_auth_intro()

        with form_column:
            with st.container(key="auth_card"):
                st.markdown(
                    """
                    <div class="auth-card-heading">
                        <h2>Create your account</h2>
                        <p>Set up an account to keep your interview practice private.</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.form("account_signup_form"):
                    email = st.text_input(
                        "Email address",
                        max_chars=254,
                    )
                    password = st.text_input(
                        "Password",
                        type="password",
                        max_chars=128,
                        help="Use at least 12 characters.",
                    )
                    confirm_password = st.text_input(
                        "Confirm password",
                        type="password",
                        max_chars=128,
                    )
                    submitted = st.form_submit_button(
                        "Create account",
                        type="primary",
                        use_container_width=True,
                    )
                if submitted:
                    if password != confirm_password:
                        st.error("The passwords do not match.")
                    else:
                        try:
                            user = create_account(email, password)
                        except AccountAlreadyExistsError as exc:
                            st.error(str(exc))
                        except ValueError as exc:
                            st.error(str(exc))
                        except sqlite3.Error:
                            st.error(
                                "Account creation is temporarily unavailable. "
                                "Please try again."
                            )
                        else:
                            action = "authenticated"

                signin_column, demo_column = st.columns(2)
                with signin_column:
                    if st.button(
                        "Back to sign in",
                        key="signup_back_signin",
                        use_container_width=True,
                    ):
                        action = "login"
                with demo_column:
                    if st.button(
                        "Try Demo",
                        key="signup_try_demo",
                        type="primary",
                        use_container_width=True,
                    ):
                        action = "demo"
                if st.button("Back to home", key="signup_back_home"):
                    action = "landing"

    return action, user
