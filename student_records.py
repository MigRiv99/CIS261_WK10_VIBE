import json
from typing import Dict, List, Optional


class Student:
    def __init__(self, name: str, student_id: Optional[str] = None,
                 test1: Optional[float] = None,
                 test2: Optional[float] = None,
                 test3: Optional[float] = None):
        self.name = name
        self.id = student_id or name
        self.test1: Optional[float] = None if test1 is None else float(test1)
        self.test2: Optional[float] = None if test2 is None else float(test2)
        self.test3: Optional[float] = None if test3 is None else float(test3)

    def set_test(self, index: int, score: float) -> None:
        if score < 0 or score > 100:
            raise ValueError("Score must be between 0 and 100")
        if index == 1:
            self.test1 = float(score)
        elif index == 2:
            self.test2 = float(score)
        elif index == 3:
            self.test3 = float(score)
        else:
            raise IndexError("Test index must be 1, 2, or 3")

    def get_tests(self) -> List[Optional[float]]:
        return [self.test1, self.test2, self.test3]

    def average(self) -> Optional[float]:
        tests = self.get_tests()
        if any(t is None for t in tests):
            return None
        return sum(float(t) for t in tests) / 3.0

    def letter_grade(self) -> Optional[str]:
        avg = self.average()
        if avg is None:
            return None
        if avg >= 90:
            return "A"
        if avg >= 80:
            return "B"
        if avg >= 70:
            return "C"
        if avg >= 60:
            return "D"
        return "F"

    def to_dict(self) -> Dict:
        return {
            "name": self.name,
            "id": self.id,
            "test1": self.test1,
            "test2": self.test2,
            "test3": self.test3,
        }

    @staticmethod
    def from_dict(data: Dict) -> 'Student':
        # support legacy 'scores' list if present
        if "scores" in data and isinstance(data["scores"], list):
            scores = data["scores"]
            t1 = scores[0] if len(scores) > 0 else None
            t2 = scores[1] if len(scores) > 1 else None
            t3 = scores[2] if len(scores) > 2 else None
            return Student(data["name"], data.get("id"), t1, t2, t3)
        return Student(
            data["name"],
            data.get("id"),
            data.get("test1"),
            data.get("test2"),
            data.get("test3"),
        )


class StudentRecords:
    def __init__(self):
        self.students: Dict[str, Student] = {}

    def add_student(self, name: str, student_id: Optional[str] = None,
                    test1: Optional[float] = None,
                    test2: Optional[float] = None,
                    test3: Optional[float] = None) -> Student:
        sid = student_id or name
        if sid in self.students:
            raise KeyError(f"Student with id '{sid}' already exists")
        s = Student(name, sid, test1, test2, test3)
        self.students[sid] = s
        return s

    def remove_student(self, student_id: str) -> None:
        del self.students[student_id]

    def get_student(self, student_id: str) -> Student:
        return self.students[student_id]

    def set_score(self, student_id: str, test_index: int, score: float) -> None:
        s = self.get_student(student_id)
        s.set_test(test_index, score)

    def list_students(self) -> List[Student]:
        return list(self.students.values())

    def search_by_name(self, name: str) -> List[Student]:
        key = name.lower()
        return [s for s in self.list_students() if key in s.name.lower()]

    def class_stats(self) -> Dict[str, Optional[float]]:
        avgs = [s.average() for s in self.list_students() if s.average() is not None]
        if not avgs:
            return {"highest": None, "lowest": None, "class_average": None}
        highest = max(avgs)
        lowest = min(avgs)
        class_avg = sum(avgs) / len(avgs)
        return {"highest": round(highest, 2), "lowest": round(lowest, 2), "class_average": round(class_avg, 2)}

    def report(self) -> List[Dict]:
        out = []
        for s in self.list_students():
            avg = s.average()
            out.append({
                "id": s.id,
                "name": s.name,
                "test1": s.test1,
                "test2": s.test2,
                "test3": s.test3,
                "average": None if avg is None else round(avg, 2),
                "grade": s.letter_grade(),
            })
        return out

    def save(self, path: str) -> None:
        # Save in pipe-delimited text format: name|id|test1|test2|test3|average|grade
        try:
            with open(path, "w", encoding="utf-8") as f:
                for s in self.list_students():
                    avg = s.average()
                    grade = s.letter_grade()
                    def fmt(v):
                        return "" if v is None else f"{v:.2f}"
                    parts = [
                        s.name or "",
                        s.id or "",
                        fmt(s.test1),
                        fmt(s.test2),
                        fmt(s.test3),
                        "" if avg is None else f"{avg:.2f}",
                        "" if grade is None else grade,
                    ]
                    f.write("|".join(parts) + "\n")
        except OSError as e:
            raise OSError(f"Failed to save to {path}: {e}") from e

    def load(self, path: str) -> None:
        # Support either JSON array (legacy) or pipe-delimited lines
        try:
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
        except FileNotFoundError as e:
            raise FileNotFoundError(f"File not found: {path}") from e
        except OSError as e:
            raise OSError(f"Failed to read {path}: {e}") from e
        text = text.strip()
        if not text:
            self.students = {}
            return
        # Try JSON first
        try:
            data = json.loads(text)
            self.students = {d.get("id", d.get("name")): Student.from_dict(d) for d in data}
            return
        except Exception:
            pass
        # Parse pipe-delimited lines: name|id|test1|test2|test3|average|grade
        students = {}
        for line in text.splitlines():
            parts = line.split("|")
            # ensure at least name and id
            if len(parts) < 2:
                continue
            name = parts[0].strip()
            sid = parts[1].strip() or name
            def parsef(i):
                try:
                    v = parts[i].strip()
                    return None if v == "" else float(v)
                except Exception:
                    return None
            t1 = parsef(2) if len(parts) > 2 else None
            t2 = parsef(3) if len(parts) > 3 else None
            t3 = parsef(4) if len(parts) > 4 else None
            s = Student(name, sid, t1, t2, t3)
            students[sid] = s
        self.students = students


if __name__ == "__main__":
    # tiny demo
    sr = StudentRecords()
    s = sr.add_student("Alice", "A001", 91, 85, 78)
    s = sr.add_student("Bob", "B001", 72, 68, 75)
    for r in sr.report():
        print(r)
