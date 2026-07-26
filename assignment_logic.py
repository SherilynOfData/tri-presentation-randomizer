import random
from dataclasses import dataclass
from typing import Optional


@dataclass
class PresentationAssignment:
    """
    Represents one presentation assignment.
    """

    section: str
    presenter: str
    programme: str
    courses: list[str]


TEAM_MEMBERS = [
    "Sherilyn",
    "Perseverance",
    "Edward",
    "Taurai",
]


PRESENTATION_SECTIONS = [
    {
        "section": "Weeks 1 and 2",
        "programme": "Course 1: Foundations of Language Modeling",
        "courses": [
            "Week 1: Introduction to Language Modeling",
            "Week 2: From N-grams to Transformers",
        ],
    },
    {
        "section": "Week 3",
        "programme": "Course 1: Foundations of Language Modeling",
        "courses": [
            "Week 3: Training a Language Model",
        ],
    },
    {
        "section": "Week 4",
        "programme": "Course 2: Text Data — Tokenization and Embeddings",
        "courses": [
            "Week 4: Introduction to Text and Data Preprocessing",
        ],
    },
    {
        "section": "Week 5",
        "programme": "Course 2: Text Data — Tokenization and Embeddings",
        "courses": [
            "Week 5: Tokenization",
        ],
    },
]


WEEK_SIX_DETAILS = {
    "section": "Week 6",
    "programme": "Course 2: Text Data — Tokenization and Embeddings",
    "courses": [
        "Week 6: Embeddings",
    ],
}


def validate_team_members(team_members: list[str]) -> None:
    """
    Validate the team member list.

    Rules:
    - At least four members are required.
    - Names cannot be empty.
    - Names must be unique.
    """

    if len(team_members) < 4:
        raise ValueError(
            "At least four team members are required."
        )

    cleaned_names = [
        member.strip().lower()
        for member in team_members
    ]

    if any(not name for name in cleaned_names):
        raise ValueError(
            "Team member names cannot be empty."
        )

    if len(cleaned_names) != len(set(cleaned_names)):
        raise ValueError(
            "Team member names must be unique."
        )


def generate_assignments(
    team_members: list[str],
    seed: Optional[int] = None,
) -> list[PresentationAssignment]:
    """
    Randomly assign presenters to Weeks 1 to 5.

    Assignment rules:
    - One person presents Weeks 1 and 2.
    - A different person presents Week 3.
    - A different person presents Week 4.
    - A different person presents Week 5.
    - Each of the four members receives one assignment.
    - Week 6 remains open to any volunteer.

    The optional seed can be used during testing to generate
    the same result each time.
    """

    validate_team_members(team_members)

    random_generator = random.Random(seed)

    selected_members = random_generator.sample(
        team_members,
        k=4,
    )

    assignments = []

    for section_details, presenter in zip(
        PRESENTATION_SECTIONS,
        selected_members,
    ):
        assignment = PresentationAssignment(
            section=section_details["section"],
            presenter=presenter,
            programme=section_details["programme"],
            courses=section_details["courses"],
        )

        assignments.append(assignment)

    return assignments


def get_week_six_volunteers(
    team_members: list[str],
) -> list[str]:
    """
    Return all team members as eligible Week 6 volunteers.

    Everyone remains eligible, including the person assigned
    to Week 5.
    """

    validate_team_members(team_members)

    return team_members.copy()


def select_week_six_volunteer(
    volunteer_name: str,
    team_members: list[str],
) -> str:
    """
    Confirm that the selected Week 6 volunteer is a team member.

    Name matching is not case-sensitive.
    """

    validate_team_members(team_members)

    cleaned_volunteer_name = volunteer_name.strip()

    if not cleaned_volunteer_name:
        raise ValueError(
            "A volunteer name must be provided."
        )

    for member in team_members:
        if member.lower() == cleaned_volunteer_name.lower():
            return member

    raise ValueError(
        f"{volunteer_name} is not an eligible team member."
    )


def format_assignments(
    assignments: list[PresentationAssignment],
) -> str:
    """
    Convert the generated assignments into readable text.
    """

    output_lines = [
        "=" * 70,
        "COHORT REVISION PRESENTATION ASSIGNMENTS",
        "=" * 70,
    ]

    for assignment in assignments:
        output_lines.extend(
            [
                "",
                f"Section: {assignment.section}",
                f"Presenter: {assignment.presenter}",
                f"Programme: {assignment.programme}",
                "Course material:",
            ]
        )

        for course in assignment.courses:
            output_lines.append(f"- {course}")

        output_lines.append("-" * 70)

    output_lines.extend(
        [
            "",
            f"Section: {WEEK_SIX_DETAILS['section']}",
            "Presenter: Open to any volunteer",
            f"Programme: {WEEK_SIX_DETAILS['programme']}",
            "Course material:",
        ]
    )

    for course in WEEK_SIX_DETAILS["courses"]:
        output_lines.append(f"- {course}")

    output_lines.append("=" * 70)

    return "\n".join(output_lines)


def display_week_six_volunteers(
    team_members: list[str],
) -> None:
    """
    Display everyone who may volunteer for Week 6.
    """

    eligible_volunteers = get_week_six_volunteers(
        team_members
    )

    print("\nEligible Week 6 volunteers:")

    for volunteer in eligible_volunteers:
        print(f"- {volunteer}")


def main() -> None:
    """
    Run the backend in the terminal.
    """

    try:
        assignments = generate_assignments(
            TEAM_MEMBERS
        )

        print(format_assignments(assignments))

        display_week_six_volunteers(
            TEAM_MEMBERS
        )

    except ValueError as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
