import argparse
import datetime
from pathlib import Path
import sys

from assignments.todo import todo_calc as todo


DEFAULT_PATH = Path.home() / ".tasks.json"


def main():
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_add = subparsers.add_parser("add")
    p_add.add_argument("title", type=str)
    p_add.add_argument("--tags", type=str)
    p_add.add_argument("--due", type=str)
    p_add.add_argument("--allow-past-due", action="store_true")

    p_list = subparsers.add_parser("list")
    p_list.add_argument("--status", choices=["open", "done"])
    p_list.add_argument("--tags", type=str)
    p_list.add_argument("--due-before", type=str)
    p_list.add_argument("--title", type=str)
    p_list.add_argument(
        "--sort-by", choices=["due", "created_at", "title"], default="created_at"
    )

    p_complete = subparsers.add_parser("complete")
    p_complete.add_argument("task_id", type=int)

    args = parser.parse_args()

    if args.command == "add":
        if args.due and not args.allow_past_due:
            try:
                due_date = datetime.fromisoformat(args.due).date()
                if due_date < datetime.now().date():
                    print(
                        f"Warning: Due date '{args.due}' is in the past.",
                        file=sys.stderr,
                    )
            except ValueError:
                print(
                    f"Error: Invalid date format for --due. Use YYYY-MM-DD.",
                    file=sys.stderr,
                )
                sys.exit(1)

        tags = args.tags.split(",") if args.tags else None
        task = todo.add_task(DEFAULT_PATH, args.title, tags=tags, due=args.due)
        print(f"Added task {task['id']}: '{task['title']}'")

    elif args.command == "list":
        tags = args.tags.split(",") if args.tags else None
        tasks = todo.list_tasks(
            DEFAULT_PATH,
            status=args.status,
            tags=tags,
            due_before=args.due_before,
            title=args.title,
            sort_by=args.sort_by,
        )
        if not tasks:
            print("No tasks found.")
            return

        print(f"{'ID':<4} {'Status':<7} {'Due Date':<12} {'Tags':<20} {'Title'}")
        print("-" * 70)

        for t in tasks:
            status = "Done" if t["done"] else "Open"
            due = t["due"] or "N/A"
            tags_str = ", ".join(t["tags"])
            print(f"{t['id']:<4} {status:<7} {due:<12} {tags_str:<20} {t['title']}")

    elif args.command == "complete":
        if todo.complete_task(DEFAULT_PATH, args.task_id):
            print(f"Task {args.task_id} marked as complete.")
        else:
            print(f"Error: Task {args.task_id} not found.", file=sys.stderr)

    elif args.command == "update":
        updates = {
            "title": args.title,
            "tags": args.tags.split(",") if args.tags else None,
            "due": args.due,
        }

        updates = {k: v for k, v in updates.items() if v is not None}
        if not updates:
            print("No update fields provided.")
            return

        if todo.update_task(DEFAULT_PATH, args.task_id, **updates):
            print(f"Task {args.task_id} updated.")
        else:
            print(f"Error: Task {args.task_id} not found.", file=sys.stderr)

    elif args.command == "delete":
        if todo.delete_task(DEFAULT_PATH, args.task_id):
            print(f"Task {args.task_id} deleted.")
        else:
            print(f"Error: Task {args.task_id} not found.", file=sys.stderr)


if __name__ == "__main__":
    main()
