from .base_repository import BaseRepository

SELECT_MEMBERS = """
    SELECT m.*,
           (SELECT COUNT(*) FROM loans l
            WHERE l.member_id = m.id AND l.return_date IS NULL) AS borrowed
    FROM members m
"""


class MemberRepository(BaseRepository):
    """All SQL for the members table is here."""

    def get_all(self):
        return self.conn.execute(SELECT_MEMBERS + " ORDER BY m.name").fetchall()

    def get_by_id(self, id):
        return self.conn.execute(SELECT_MEMBERS + " WHERE m.id = %s", (id,)).fetchone()

    def get_by_student_no(self, student_no):
        return self.conn.execute(
            SELECT_MEMBERS + " WHERE m.student_no = %s", (student_no,)
        ).fetchone()

    def add(self, data):
        self.conn.execute(
            "INSERT INTO members (student_no, name, course) VALUES (%s, %s, %s)",
            (data["student_no"], data["name"], data["course"]),
        )

    def update(self, id, data):
        self.conn.execute(
            "UPDATE members SET student_no = %s, name = %s, course = %s WHERE id = %s",
            (data["student_no"], data["name"], data["course"], id),
        )

    def delete(self, id):
        self.conn.execute("DELETE FROM members WHERE id = %s", (id,))
