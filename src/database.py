import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).parent / "activities.db"

SEED_ACTIVITIES = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"],
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"],
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"],
    },
    "Soccer Team": {
        "description": "Join the school soccer team and compete in matches",
        "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
        "max_participants": 22,
        "participants": ["liam@mergington.edu", "noah@mergington.edu"],
    },
    "Basketball Team": {
        "description": "Practice and play basketball with the school team",
        "schedule": "Wednesdays and Fridays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["ava@mergington.edu", "mia@mergington.edu"],
    },
    "Art Club": {
        "description": "Explore your creativity through painting and drawing",
        "schedule": "Thursdays, 3:30 PM - 5:00 PM",
        "max_participants": 15,
        "participants": ["amelia@mergington.edu", "harper@mergington.edu"],
    },
    "Drama Club": {
        "description": "Act, direct, and produce plays and performances",
        "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
        "max_participants": 20,
        "participants": ["ella@mergington.edu", "scarlett@mergington.edu"],
    },
    "Math Club": {
        "description": "Solve challenging problems and participate in math competitions",
        "schedule": "Tuesdays, 3:30 PM - 4:30 PM",
        "max_participants": 10,
        "participants": ["james@mergington.edu", "benjamin@mergington.edu"],
    },
    "Debate Team": {
        "description": "Develop public speaking and argumentation skills",
        "schedule": "Fridays, 4:00 PM - 5:30 PM",
        "max_participants": 12,
        "participants": ["charlotte@mergington.edu", "henry@mergington.edu"],
    },
}


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS activities (
                name TEXT PRIMARY KEY,
                description TEXT NOT NULL,
                schedule TEXT NOT NULL,
                max_participants INTEGER NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS participants (
                activity_name TEXT NOT NULL,
                email TEXT NOT NULL,
                PRIMARY KEY (activity_name, email),
                FOREIGN KEY (activity_name)
                    REFERENCES activities(name)
                    ON DELETE CASCADE
            )
            """
        )

        for name, details in SEED_ACTIVITIES.items():
            connection.execute(
                """
                INSERT OR IGNORE INTO activities
                    (name, description, schedule, max_participants)
                VALUES (?, ?, ?, ?)
                """,
                (
                    name,
                    details["description"],
                    details["schedule"],
                    details["max_participants"],
                ),
            )
            for email in details["participants"]:
                connection.execute(
                    """
                    INSERT OR IGNORE INTO participants
                        (activity_name, email)
                    VALUES (?, ?)
                    """,
                    (name, email),
                )


def get_activities():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT name, description, schedule, max_participants
            FROM activities
            ORDER BY name
            """
        ).fetchall()

        activities = {}
        for row in rows:
            participants = connection.execute(
                """
                SELECT email
                FROM participants
                WHERE activity_name = ?
                ORDER BY email
                """,
                (row["name"],),
            ).fetchall()
            activities[row["name"]] = {
                "description": row["description"],
                "schedule": row["schedule"],
                "max_participants": row["max_participants"],
                "participants": [participant["email"] for participant in participants],
            }
        return activities


def activity_exists(activity_name):
    with get_connection() as connection:
        return (
            connection.execute(
                "SELECT 1 FROM activities WHERE name = ?",
                (activity_name,),
            ).fetchone()
            is not None
        )


def participant_exists(activity_name, email):
    with get_connection() as connection:
        return (
            connection.execute(
                """
                SELECT 1 FROM participants
                WHERE activity_name = ? AND email = ?
                """,
                (activity_name, email),
            ).fetchone()
            is not None
        )


def add_participant(activity_name, email):
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO participants (activity_name, email)
            VALUES (?, ?)
            """,
            (activity_name, email),
        )


def remove_participant(activity_name, email):
    with get_connection() as connection:
        connection.execute(
            """
            DELETE FROM participants
            WHERE activity_name = ? AND email = ?
            """,
            (activity_name, email),
        )
