"""Check one registered outcome against complete, current BasicOps reads. No writes."""
import json
import sys


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def valid(value):
    return type(value) is int and value > 0


def members(data):
    require(data["complete_pages"] is True, "incomplete read")
    project, key = data["project_id"], data["parent_id"]
    require(valid(project) and valid(key), "invalid identity")
    expected = data["registered_ids"]
    require(isinstance(expected, list) and expected and all(map(valid, expected))
            and key not in expected and len(set(expected)) == len(expected),
            "invalid register")

    def index(rows):
        require(isinstance(rows, list), "missing list")
        result = {}
        for row in rows:
            ident = row["id"]
            require(valid(ident) and ident not in result, "duplicate or invalid ID")
            require(valid(row["project"]["id"]) and row["project"]["id"] == project,
                    "wrong project")
            result[ident] = row
        return result

    def snapshot(row):
        return (row["title"], row["url"], row["status"], row["updated"],
                row.get("section", {}).get("id"), row.get("assignee", {}).get("id"),
                row.get("dueDate"), row.get("description"))

    board = index(data["project_tasks"])
    children = index(data["subtasks"])
    require(key in board and key in index([data["parent"]]), "parent missing")
    require(snapshot(board[key]) == snapshot(data["parent"]), "parent changed")
    require(set(children) == set(expected), "membership changed")
    for ident in expected:
        child = children[ident]
        require(child.get("parentTaskId", key) == key, "wrong parent")
        if ident in board:
            require(board[ident].get("parentTaskId", key) == key
                    and snapshot(child) == snapshot(board[ident]), "child changed")
    return list(expected)


def main():
    try:
        result = members(json.load(sys.stdin))
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        print(json.dumps({"action": "hold", "reason": "reconcile outcome membership"}))
        return 1
    print(json.dumps({"action": "inspect-only", "member_ids": result}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
