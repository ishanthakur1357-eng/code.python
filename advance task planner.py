"""
Advanced Task Planner

A feature-rich command-line personal task tracker with persistent storage,
search, filtering, and summary reporting.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


DATA_FILE = Path("task_planner_data.json")


@dataclass
class Task:
    title: str
    description: str = ""
    category: str = "general"
    due_date: Optional[str] = None
    priority: int = 2
    completed: bool = False
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    id: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Task":
        return cls(**data)


class TaskPlanner:
    def __init__(self, storage_path: Path = DATA_FILE):
        self.storage_path = storage_path
        self.tasks: List[Task] = []
        self._load()

    def _load(self) -> None:
        if not self.storage_path.exists():
            self.tasks = []
            return

        try:
            with self.storage_path.open("r", encoding="utf-8") as handle:
                raw = json.load(handle)
        except (FileNotFoundError, json.JSONDecodeError):
            self.tasks = []
            return

        self.tasks = [Task.from_dict(task) for task in raw.get("tasks", [])]

    def _save(self) -> None:
        payload = {"tasks": [task.to_dict() for task in self.tasks]}
        with self.storage_path.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)

    def next_id(self) -> int:
        if not self.tasks:
            return 1
        return max(task.id for task in self.tasks) + 1

    def add_task(
        self,
        title: str,
        description: str = "",
        category: str = "general",
        due_date: Optional[str] = None,
        priority: int = 2,
    ) -> Task:
        title = title.strip()
        if not title:
            raise ValueError("Task title cannot be empty.")

        if not 1 <= priority <= 5:
            raise ValueError("Priority must be between 1 and 5.")

        task = Task(
            id=self.next_id(),
            title=title,
            description=description.strip(),
            category=category.strip() or "general",
            due_date=due_date,
            priority=priority,
        )
        self.tasks.append(task)
        self._save()
        return task

    def get_task(self, task_id: int) -> Optional[Task]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def complete_task(self, task_id: int) -> Optional[Task]:
        task = self.get_task(task_id)
        if task is None:
            return None
        task.completed = True
        self._save()
        return task

    def delete_task(self, task_id: int) -> bool:
        original_count = len(self.tasks)
        self.tasks = [task for task in self.tasks if task.id != task_id]
        if len(self.tasks) != original_count:
            self._save()
            return True
        return False

    def search(self, term: str) -> List[Task]:
        query = term.lower().strip()
        if not query:
            return list(self.tasks)

        results: List[Task] = []
        for task in self.tasks:
            haystack = " ".join(
                [
                    task.title,
                    task.description,
                    task.category,
                    task.due_date or "",
                    str(task.priority),
                ]
            ).lower()
            if query in haystack:
                results.append(task)
        return results

    def list_tasks(
        self,
        *,
        show_completed: bool = True,
        category: Optional[str] = None,
        priority: Optional[int] = None,
    ) -> List[Task]:
        tasks = []
        for task in self.tasks:
            if not show_completed and task.completed:
                continue
            if category and task.category.lower() != category.lower():
                continue
            if priority is not None and task.priority != priority:
                continue
            tasks.append(task)

        return sorted(
            tasks,
            key=lambda item: (
                item.completed,
                6 - item.priority,
                item.due_date or "9999-12-31",
                item.title.lower(),
            ),
        )

    def summary(self) -> Dict[str, Any]:
        total = len(self.tasks)
        completed = sum(1 for task in self.tasks if task.completed)
        pending = total - completed
        by_category: Dict[str, int] = {}
        for task in self.tasks:
            by_category[task.category] = by_category.get(task.category, 0) + 1

        priorities = {level: 0 for level in range(1, 6)}
        for task in self.tasks:
            priorities[task.priority] += 1

        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "completion_rate": round((completed / total) * 100, 2) if total else 0.0,
            "categories": dict(sorted(by_category.items())),
            "priorities": priorities,
        }

    def print_tasks(self, tasks: Iterable[Task], include_completed: bool = True) -> None:
        tasks = list(tasks)
        if not tasks:
            print("No tasks found.")
            return

        for task in tasks:
            status = "[X]" if task.completed else "[ ]"
            due = f" | due: {task.due_date}" if task.due_date else ""
            print(
                f"{status} #{task.id} [{task.category}] prio={task.priority}{due} - {task.title}"
            )
            if task.description:
                print(f"    {task.description}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Advanced Task Planner")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title")
    add_parser.add_argument("--description", default="")
    add_parser.add_argument("--category", default="general")
    add_parser.add_argument("--due", default=None)
    add_parser.add_argument("--priority", type=int, default=2)

    list_parser = subparsers.add_parser("list", help="List tasks")
    list_parser.add_argument("--all", action="store_true", help="Include completed tasks")
    list_parser.add_argument("--category", default=None)
    list_parser.add_argument("--priority", type=int, default=None)

    complete_parser = subparsers.add_parser("complete", help="Mark a task complete")
    complete_parser.add_argument("task_id", type=int)

    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("task_id", type=int)

    search_parser = subparsers.add_parser("search", help="Search tasks")
    search_parser.add_argument("query")

    summary_parser = subparsers.add_parser("summary", help="Show task summary")

    return parser.parse_args()


def main() -> None:
    args = parse_args()
    planner = TaskPlanner(DATA_FILE)

    if args.command == "add":
        try:
            task = planner.add_task(
                title=args.title,
                description=args.description,
                category=args.category,
                due_date=args.due,
                priority=args.priority,
            )
            print(f"Added task #{task.id}: {task.title}")
        except ValueError as exc:
            print(f"Error: {exc}")

    elif args.command == "list":
        tasks = planner.list_tasks(
            show_completed=args.all,
            category=args.category,
            priority=args.priority,
        )
        planner.print_tasks(tasks, include_completed=args.all)

    elif args.command == "complete":
        task = planner.complete_task(args.task_id)
        if task is None:
            print(f"Task #{args.task_id} not found.")
        else:
            print(f"Completed task #{task.id}: {task.title}")

    elif args.command == "delete":
        removed = planner.delete_task(args.task_id)
        if removed:
            print(f"Deleted task #{args.task_id}.")
        else:
            print(f"Task #{args.task_id} not found.")

    elif args.command == "search":
        results = planner.search(args.query)
        planner.print_tasks(results)

    elif args.command == "summary":
        summary = planner.summary()
        print("Task Summary")
        print(f"Total: {summary['total']}")
        print(f"Completed: {summary['completed']}")
        print(f"Pending: {summary['pending']}")
        print(f"Completion rate: {summary['completion_rate']}%")
        print("Categories:")
        for category, count in summary["categories"].items():
            print(f"  - {category}: {count}")
        print("Priority breakdown:")
        for priority, count in summary["priorities"].items():
            print(f"  - {priority}: {count}")


if __name__ == "__main__":
    main()
