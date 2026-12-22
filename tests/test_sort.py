import func


def test_sort_by_size():
    rows = [("100 KB", "a"), ("", "folder"), ("20 KB", "b")]

    result = sorted(rows, key=func.sort_key_size)

    assert [row[1] for row in result] == ["folder", "b", "a"]


def test_sort_by_date():
    rows = [
        ("01-02-2025 10:00", "february"),
        ("15-01-2025 10:00", "january"),
        ("31-12-2024 10:00", "december"),
    ]

    result = sorted(rows, key=func.sort_key_dates)

    assert [row[1] for row in result] == ["december", "january", "february"]