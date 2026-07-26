from datetime import datetime
from io import BytesIO
from textwrap import dedent
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

import streamlit as st
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from assignment_logic import (
    TEAM_MEMBERS,
    WEEK_SIX_DETAILS,
    generate_assignments,
)


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="TRI Presentation Randomizer",
    page_icon="🎲",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ---------------------------------------------------------
# CUSTOM STYLING
# ---------------------------------------------------------

st.markdown(
    dedent(
        """
        <style>
            :root {
                --primary: #14213d;
                --secondary: #263b80;
                --background: #f5f7fb;
                --card: #ffffff;
                --border: #e1e6ee;
                --muted: #64748b;
                --volunteer-background: #fff8e8;
                --volunteer-border: #f0d58c;
            }

            .stApp {
                background-color: var(--background);
            }

            .block-container {
                max-width: 1200px;
                padding-top: 2rem;
                padding-bottom: 3rem;
            }

            .main-title {
                text-align: center;
                font-size: clamp(2rem, 5vw, 2.8rem);
                font-weight: 800;
                color: var(--primary);
                line-height: 1.15;
                margin-bottom: 0.45rem;
            }

            .subtitle {
                max-width: 720px;
                margin: 0 auto 2rem auto;
                text-align: center;
                font-size: clamp(0.95rem, 2.4vw, 1.08rem);
                color: #5f6b7a;
                line-height: 1.6;
            }

            .team-container {
                background: var(--card);
                border: 1px solid var(--border);
                border-radius: 18px;
                padding: 1.4rem;
                margin-bottom: 1.5rem;
                box-shadow: 0 8px 24px rgba(20, 33, 61, 0.06);
            }

            .team-heading {
                font-size: 1rem;
                font-weight: 700;
                color: var(--primary);
                margin-bottom: 0.75rem;
            }

            .member-name {
                display: inline-block;
                background-color: #eef2ff;
                color: var(--secondary);
                border: 1px solid #dce3ff;
                border-radius: 999px;
                padding: 0.48rem 0.85rem;
                margin: 0.2rem;
                font-size: 0.9rem;
                font-weight: 650;
            }

            .assignment-card {
                height: 100%;
                min-height: 235px;
                background: var(--card);
                border: 1px solid var(--border);
                border-radius: 18px;
                padding: 1.45rem;
                margin-bottom: 1rem;
                box-shadow: 0 8px 24px rgba(20, 33, 61, 0.07);
                transition:
                    transform 0.2s ease,
                    box-shadow 0.2s ease;
            }

            .assignment-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 12px 28px rgba(20, 33, 61, 0.10);
            }

            .section-label {
                color: var(--muted);
                font-size: 0.78rem;
                font-weight: 750;
                text-transform: uppercase;
                letter-spacing: 0.08rem;
                margin-bottom: 0.3rem;
            }

            .presenter-name {
                color: var(--primary);
                font-size: clamp(1.35rem, 3vw, 1.7rem);
                font-weight: 800;
                line-height: 1.2;
                margin-bottom: 0.9rem;
            }

            .programme-name {
                color: #374151;
                font-size: 0.92rem;
                font-weight: 700;
                line-height: 1.45;
                margin-bottom: 0.8rem;
            }

            .course-item {
                color: #4b5563;
                font-size: 0.92rem;
                line-height: 1.55;
                margin-bottom: 0.35rem;
            }

            .volunteer-card {
                background: var(--volunteer-background);
                border: 1px solid var(--volunteer-border);
                border-radius: 18px;
                padding: 1.5rem;
                margin-top: 0.5rem;
                margin-bottom: 1.5rem;
                box-shadow: 0 8px 22px rgba(128, 91, 0, 0.07);
            }

            .volunteer-title {
                color: #805b00;
                font-size: clamp(1.25rem, 3vw, 1.5rem);
                font-weight: 800;
                margin-bottom: 0.55rem;
            }

            .volunteer-text {
                color: #664d03;
                font-size: 0.94rem;
                line-height: 1.6;
                margin-top: 0.75rem;
            }

            .audit-card {
                display: flex;
                justify-content: space-between;
                gap: 1rem;
                flex-wrap: wrap;
                background-color: #eef2ff;
                border: 1px solid #d8e0ff;
                border-radius: 14px;
                padding: 1rem 1.2rem;
                margin-top: 0.5rem;
                margin-bottom: 1.5rem;
            }

            .audit-item {
                flex: 1;
                min-width: 180px;
            }

            .audit-label {
                color: #64748b;
                font-size: 0.75rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.06rem;
                margin-bottom: 0.2rem;
            }

            .audit-value {
                color: #14213d;
                font-size: 1rem;
                font-weight: 750;
            }

            .audit-warning {
                background-color: #fff4e5;
                border: 1px solid #f2c879;
                color: #805b00;
                border-radius: 12px;
                padding: 0.85rem 1rem;
                margin-bottom: 1.5rem;
                font-size: 0.92rem;
                font-weight: 650;
            }

            .footer-text {
                text-align: center;
                color: #7a8492;
                font-size: 0.82rem;
                padding-top: 2rem;
                padding-bottom: 1rem;
            }

            div.stButton > button,
            div.stDownloadButton > button {
                width: 100%;
                min-height: 46px;
                border-radius: 11px;
                font-size: 0.98rem;
                font-weight: 700;
            }

            @media (max-width: 768px) {
                .block-container {
                    padding-top: 1.25rem;
                    padding-left: 1rem;
                    padding-right: 1rem;
                }

                .main-title {
                    text-align: left;
                }

                .subtitle {
                    text-align: left;
                    margin-left: 0;
                }

                .team-container,
                .assignment-card,
                .volunteer-card {
                    border-radius: 14px;
                    padding: 1.15rem;
                }

                .assignment-card {
                    min-height: auto;
                }

                .member-name {
                    font-size: 0.84rem;
                    padding: 0.42rem 0.7rem;
                }

                .audit-card {
                    display: block;
                }

                .audit-item {
                    margin-bottom: 0.9rem;
                }

                .audit-item:last-child {
                    margin-bottom: 0;
                }
            }
        </style>
        """
    ),
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------

if "assignments" not in st.session_state:
    st.session_state.assignments = None

if "selection_count" not in st.session_state:
    st.session_state.selection_count = 0

if "selection_timestamp" not in st.session_state:
    st.session_state.selection_timestamp = None


# ---------------------------------------------------------
# RANDOMIZER FUNCTIONS
# ---------------------------------------------------------

def run_randomizer() -> None:
    """Generate assignments and record the date, time, and run count."""

    st.session_state.assignments = generate_assignments(
        TEAM_MEMBERS
    )

    st.session_state.selection_count += 1

    south_africa_timezone = ZoneInfo(
        "Africa/Johannesburg"
    )

    st.session_state.selection_timestamp = datetime.now(
        south_africa_timezone
    )


def reset_randomizer() -> None:
    """
    Clear the displayed assignments without resetting the run count.

    The run count is retained for transparency during the session.
    """

    st.session_state.assignments = None
    st.session_state.selection_timestamp = None


# ---------------------------------------------------------
# HTML DISPLAY FUNCTIONS
# ---------------------------------------------------------

def display_assignment_card(assignment) -> None:
    """Display one assignment as a styled HTML card."""

    course_items = "".join(
        (
            '<div class="course-item">'
            f'&bull; {escape(course)}'
            "</div>"
        )
        for course in assignment.courses
    )

    card_html = (
        '<div class="assignment-card">'
        f'<div class="section-label">{escape(assignment.section)}</div>'
        f'<div class="presenter-name">{escape(assignment.presenter)}</div>'
        f'<div class="programme-name">{escape(assignment.programme)}</div>'
        f"{course_items}"
        "</div>"
    )

    st.markdown(
        card_html,
        unsafe_allow_html=True,
    )


def display_week_six_card() -> None:
    """Display the voluntary Week 6 assignment."""

    course_items = "".join(
        (
            '<div class="course-item">'
            f'&bull; {escape(course)}'
            "</div>"
        )
        for course in WEEK_SIX_DETAILS["courses"]
    )

    volunteer_names = ", ".join(
        escape(member)
        for member in TEAM_MEMBERS
    )

    card_html = (
        '<div class="volunteer-card">'
        f'<div class="section-label">'
        f'{escape(WEEK_SIX_DETAILS["section"])}'
        "</div>"
        '<div class="volunteer-title">'
        "Open to any volunteer"
        "</div>"
        f'<div class="programme-name">'
        f'{escape(WEEK_SIX_DETAILS["programme"])}'
        "</div>"
        f"{course_items}"
        '<div class="volunteer-text">'
        "<strong>Eligible volunteers:</strong> "
        f"{volunteer_names}"
        "</div>"
        "</div>"
    )

    st.markdown(
        card_html,
        unsafe_allow_html=True,
    )


def display_audit_record() -> None:
    """Display the latest randomization date, time, and session run count."""

    timestamp = st.session_state.selection_timestamp

    if timestamp is None:
        return

    formatted_date = timestamp.strftime(
        "%d %B %Y"
    )

    formatted_time = timestamp.strftime(
        "%H:%M:%S SAST"
    )

    audit_html = (
        '<div class="audit-card">'
        '<div class="audit-item">'
        '<div class="audit-label">Date selected</div>'
        f'<div class="audit-value">{formatted_date}</div>'
        "</div>"
        '<div class="audit-item">'
        '<div class="audit-label">Time selected</div>'
        f'<div class="audit-value">{formatted_time}</div>'
        "</div>"
        '<div class="audit-item">'
        '<div class="audit-label">Randomizer run count</div>'
        f'<div class="audit-value">{st.session_state.selection_count}</div>'
        "</div>"
        "</div>"
    )

    st.markdown(
        audit_html,
        unsafe_allow_html=True,
    )

    if st.session_state.selection_count > 1:
        st.markdown(
            (
                '<div class="audit-warning">'
                "This randomizer has been run "
                f"{st.session_state.selection_count} times "
                "during the current browser session."
                "</div>"
            ),
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------
# PDF GENERATION
# ---------------------------------------------------------

def build_assignments_pdf() -> bytes:
    """Create a downloadable PDF containing the assignments and audit record."""

    assignments = st.session_state.assignments

    if assignments is None:
        return b""

    timestamp = st.session_state.selection_timestamp

    if timestamp is not None:
        formatted_date = timestamp.strftime(
            "%d %B %Y"
        )
        formatted_time = timestamp.strftime(
            "%H:%M:%S SAST"
        )
    else:
        formatted_date = "Not recorded"
        formatted_time = "Not recorded"

    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title="TRI Presentation Assignments",
        author="TRI Cohort",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        name="DocumentTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#14213D"),
        spaceAfter=6,
    )

    subtitle_style = ParagraphStyle(
        name="DocumentSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=16,
    )

    section_style = ParagraphStyle(
        name="SectionLabel",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#64748B"),
        spaceAfter=4,
    )

    presenter_style = ParagraphStyle(
        name="Presenter",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#14213D"),
        spaceAfter=7,
    )

    programme_style = ParagraphStyle(
        name="Programme",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#374151"),
        spaceAfter=7,
    )

    body_style = ParagraphStyle(
        name="Body",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=3,
    )

    volunteer_style = ParagraphStyle(
        name="Volunteer",
        parent=presenter_style,
        textColor=colors.HexColor("#805B00"),
    )

    story = [
        Paragraph(
            "TRI Presentation Assignments",
            title_style,
        ),
        Paragraph(
            "Cohort revision presentation schedule",
            subtitle_style,
        ),
        Paragraph(
            (
                f"<b>Date selected:</b> {formatted_date}<br/>"
                f"<b>Time selected:</b> {formatted_time}<br/>"
                f"<b>Randomizer run count:</b> "
                f"{st.session_state.selection_count}"
            ),
            body_style,
        ),
        Spacer(1, 12),
    ]

    assignment_cards = []

    for assignment in assignments:
        card_content = [
            Paragraph(
                escape(assignment.section.upper()),
                section_style,
            ),
            Paragraph(
                escape(assignment.presenter),
                presenter_style,
            ),
            Paragraph(
                escape(assignment.programme),
                programme_style,
            ),
        ]

        for course in assignment.courses:
            card_content.append(
                Paragraph(
                    f"&bull; {escape(course)}",
                    body_style,
                )
            )

        card_table = Table(
            [[card_content]],
            colWidths=[78 * mm],
        )

        card_table.setStyle(
            TableStyle(
                [
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, -1),
                        colors.white,
                    ),
                    (
                        "BOX",
                        (0, 0),
                        (-1, -1),
                        0.7,
                        colors.HexColor("#DDE3EC"),
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        11,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        11,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        11,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        11,
                    ),
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "TOP",
                    ),
                ]
            )
        )

        assignment_cards.append(card_table)

    assignment_grid = Table(
        [
            [assignment_cards[0], assignment_cards[1]],
            [assignment_cards[2], assignment_cards[3]],
        ],
        colWidths=[84 * mm, 84 * mm],
        hAlign="CENTER",
    )

    assignment_grid.setStyle(
        TableStyle(
            [
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    3,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    3,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    4,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    4,
                ),
            ]
        )
    )

    story.append(assignment_grid)
    story.append(Spacer(1, 10))

    week_six_content = [
        Paragraph(
            escape(WEEK_SIX_DETAILS["section"].upper()),
            section_style,
        ),
        Paragraph(
            "Open to any volunteer",
            volunteer_style,
        ),
        Paragraph(
            escape(WEEK_SIX_DETAILS["programme"]),
            programme_style,
        ),
    ]

    for course in WEEK_SIX_DETAILS["courses"]:
        week_six_content.append(
            Paragraph(
                f"&bull; {escape(course)}",
                body_style,
            )
        )

    week_six_content.append(
        Spacer(1, 4)
    )

    week_six_content.append(
        Paragraph(
            "<b>Eligible volunteers:</b> "
            + escape(", ".join(TEAM_MEMBERS)),
            body_style,
        )
    )

    week_six_table = Table(
        [[week_six_content]],
        colWidths=[168 * mm],
        hAlign="CENTER",
    )

    week_six_table.setStyle(
        TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, -1),
                    colors.HexColor("#FFF8E8"),
                ),
                (
                    "BOX",
                    (0, 0),
                    (-1, -1),
                    0.7,
                    colors.HexColor("#F0D58C"),
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    12,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    12,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    12,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    12,
                ),
            ]
        )
    )

    story.append(
        KeepTogether(week_six_table)
    )

    document.build(story)

    pdf_buffer.seek(0)
    return pdf_buffer.getvalue()


# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------

st.markdown(
    (
        '<div class="main-title">'
        "🎲 TRI Presentation Randomizer"
        "</div>"
    ),
    unsafe_allow_html=True,
)

st.markdown(
    (
        '<div class="subtitle">'
        "Randomly assign revision topics to the four active "
        "cohort members."
        "</div>"
    ),
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# TEAM MEMBERS
# ---------------------------------------------------------

member_html = "".join(
    (
        '<span class="member-name">'
        f"{escape(member)}"
        "</span>"
    )
    for member in TEAM_MEMBERS
)

st.markdown(
    (
        '<div class="team-container">'
        '<div class="team-heading">'
        "Active team members"
        "</div>"
        f"{member_html}"
        "</div>"
    ),
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# RANDOMIZER BUTTONS
# ---------------------------------------------------------

button_column_1, button_column_2 = st.columns(
    [3, 1]
)

with button_column_1:
    button_label = (
        "🎲 Randomly Select Presenters"
        if st.session_state.assignments is None
        else "🔄 Randomize Again"
    )

    st.button(
        button_label,
        type="primary",
        on_click=run_randomizer,
        use_container_width=True,
    )

with button_column_2:
    st.button(
        "Reset",
        on_click=reset_randomizer,
        use_container_width=True,
        disabled=st.session_state.assignments is None,
    )


# ---------------------------------------------------------
# INITIAL SCREEN
# ---------------------------------------------------------

if st.session_state.assignments is None:
    st.info(
        "Click **Randomly Select Presenters** to generate "
        "the presentation schedule."
    )

    st.markdown("### Assignment rules")

    st.markdown(
        """
- One person presents **Weeks 1 and 2**.
- A different person presents **Week 3**.
- A different person presents **Week 4**.
- A different person presents **Week 5**.
- **Week 6** is open to any volunteer.
        """
    )


# ---------------------------------------------------------
# ASSIGNMENT RESULTS
# ---------------------------------------------------------

else:
    st.success(
        "The presenters have been selected successfully."
    )

    st.markdown("## Presentation assignments")

    display_audit_record()

    assignments = st.session_state.assignments

    first_row = st.columns(
        2,
        gap="medium",
    )

    with first_row[0]:
        display_assignment_card(assignments[0])

    with first_row[1]:
        display_assignment_card(assignments[1])

    second_row = st.columns(
        2,
        gap="medium",
    )

    with second_row[0]:
        display_assignment_card(assignments[2])

    with second_row[1]:
        display_assignment_card(assignments[3])

    display_week_six_card()

    pdf_data = build_assignments_pdf()

    st.download_button(
        label="📄 Download Assignments as PDF",
        data=pdf_data,
        file_name="tri_presentation_assignments.pdf",
        mime="application/pdf",
        use_container_width=True,
    )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.markdown(
    (
        '<div class="footer-text">'
        "TRI Cohort Revision Presentation Assignment Tool"
        "</div>"
    ),
    unsafe_allow_html=True,
)
