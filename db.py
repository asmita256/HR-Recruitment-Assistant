import sqlite3

DATABASE_NAME = "recruitment.db"


def create_table():
    connection = sqlite3.connect(DATABASE_NAME)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS resume_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            resume_name TEXT NOT NULL,
            job_description TEXT NOT NULL,
            comparison_result TEXT NOT NULL,
            review_decision TEXT NOT NULL DEFAULT 'Not reviewed',
            recruiter_note TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_review(
    resume_name,
    job_description,
    comparison_result,
    review_decision,
    recruiter_note,
):
    connection = sqlite3.connect(DATABASE_NAME)

    connection.execute("""
        INSERT INTO resume_reviews (
            resume_name,
            job_description,
            comparison_result,
            review_decision,
            recruiter_note
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        resume_name,
        job_description,
        comparison_result,
        review_decision,
        recruiter_note,
    ))

    connection.commit()
    connection.close()

def get_reviews():
    conn = sqlite3.connect("recruitment.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            resume_name,
            job_description,
            comparison_result,
            review_decision,
            recruiter_note,
            created_at
        FROM resume_reviews
        ORDER BY id DESC
    """)

    reviews = cursor.fetchall()
    conn.close()

    return reviews



def delete_review(review_id):
    connection = sqlite3.connect(DATABASE_NAME)
    connection.execute(
        "DELETE FROM resume_reviews WHERE id = ?",
        (review_id,),
    )
    connection.commit()
    connection.close()