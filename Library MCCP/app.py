from typing import Dict, List

from fastmcp import FastMCP

mcp = FastMCP("Library Server")

# ==========================================================
# Database
# ==========================================================

BOOKS: Dict[str, Dict] = {
    "978-0140449136": {
        "title": "The Odyssey",
        "author": "Homer",
        "available_copies": 3,
    },
    "978-0061120084": {
        "title": "To Kill a Mockingbird",
        "author": "Harper Lee",
        "available_copies": 2,
    },
    "978-0451524935": {
        "title": "1984",
        "author": "George Orwell",
        "available_copies": 0,
    },
    "978-0743273565": {
        "title": "The Great Gatsby",
        "author": "F. Scott Fitzgerald",
        "available_copies": 4,
    },
    "978-0141439518": {
        "title": "Pride and Prejudice",
        "author": "Jane Austen",
        "available_copies": 1,
    },
    "978-0547928227": {
        "title": "The Hobbit",
        "author": "J.R. Tolkien",
        "available_copies": 5,
    },
    "978-0307277671": {
        "title": "Sapiens",
        "author": "Yuval Noah Harari",
        "available_copies": 2,
    },
    "978-0385504201": {
        "title": "The Alchemist",
        "author": "Paulo Coelho",
        "available_copies": 3,
    },
}

# Mock member borrow history
MEMBER_HISTORY: Dict[str, List[str]] = {
    "M001": ["978-0140449136", "978-0061120084"],
    "M002": ["978-0547928227"],
    "M003": [],
}

# ==========================================================
# TOOLS
# ==========================================================


@mcp.tool()
def search_books(query: str) -> str:
    """
    Find books in the library catalogue by searching title or author.

    Args:
        query: Keyword to search.

    Returns:
        Formatted string of matching books with ISBN and availability.
    """
    query = query.lower()
    results = []

    for isbn, book in BOOKS.items():
        if (
            query in book["title"].lower()
            or query in book["author"].lower()
        ):
            results.append(
                f"ISBN: {isbn} | "
                f"{book['title']} by {book['author']} | "
                f"Copies: {book['available_copies']}"
            )

    if not results:
        return f"No books found matching '{query}'"

    return "\n".join(results)


@mcp.tool()
def check_availability(isbn: str) -> str:
    """
    Check how many copies of a specific book are available.

    Args:
        isbn: ISBN of the book.

    Returns:
        Number of copies available or an error message.
    """
    if isbn not in BOOKS:
        return f"Error: Book with ISBN {isbn} not found"

    copies = BOOKS[isbn]["available_copies"]

    return (
        f"Book: {BOOKS[isbn]['title']} | "
        f"Available copies: {copies}"
    )


@mcp.tool()
def borrow_book(isbn: str, member_id: str) -> str:
    """
    Borrow a book.

    Args:
        isbn: ISBN of the book.
        member_id: Library member ID.

    Returns:
        Success or error message.
    """
    if isbn not in BOOKS:
        return f"Error: Book with ISBN {isbn} not found"

    if BOOKS[isbn]["available_copies"] <= 0:
        return (
            f"Error: No copies of "
            f"'{BOOKS[isbn]['title']}' available to borrow"
        )

    BOOKS[isbn]["available_copies"] -= 1

    # Update member history
    if member_id not in MEMBER_HISTORY:
        MEMBER_HISTORY[member_id] = []

    MEMBER_HISTORY[member_id].append(isbn)

    return (
        f"Success: '{BOOKS[isbn]['title']}' borrowed by {member_id}. "
        f"Copies left: {BOOKS[isbn]['available_copies']}"
    )


@mcp.tool()
def return_book(isbn: str, member_id: str) -> str:
    """
    Return a borrowed book.

    Args:
        isbn: ISBN of the book.
        member_id: Library member ID.

    Returns:
        Success or error message.
    """
    if isbn not in BOOKS:
        return f"Error: Book with ISBN {isbn} not found"

    BOOKS[isbn]["available_copies"] += 1

    # Remove from member history if present
    if (
        member_id in MEMBER_HISTORY
        and isbn in MEMBER_HISTORY[member_id]
    ):
        MEMBER_HISTORY[member_id].remove(isbn)

    return (
        f"Success: '{BOOKS[isbn]['title']}' returned by {member_id}. "
        f"Copies now: {BOOKS[isbn]['available_copies']}"
    )


# ==========================================================
# RESOURCES
# ==========================================================


@mcp.resource("library://info/hours")
def get_library_hours() -> str:
    """
    Static resource that returns the library operating hours.
    """
    return (
        "Library Hours:\n"
        "Mon-Fri: 8:00 AM - 8:00 PM\n"
        "Sat: 10:00 AM - 6:00 PM\n"
        "Sun: Closed"
    )


@mcp.resource("member://{member_id}/history")
def get_member_history(member_id: str) -> str:
    """
    Dynamic resource that returns a member's borrowing history.
    """
    if (
        member_id not in MEMBER_HISTORY
        or not MEMBER_HISTORY[member_id]
    ):
        return f"No borrow history found for member {member_id}"

    books = []

    for isbn in MEMBER_HISTORY[member_id]:
        if isbn in BOOKS:
            books.append(
                f"{BOOKS[isbn]['title']} by "
                f"{BOOKS[isbn]['author']} - ISBN: {isbn}"
            )

    return (
        f"Borrow History for {member_id}:\n"
        + "\n".join(books)
    )


# ==========================================================
# PROMPT
# ==========================================================


@mcp.prompt()
def recommend_books(genre: str, mood: str) -> str:
    """
    Generate a prompt for recommending books.

    Args:
        genre: Preferred genre.
        mood: Desired reading mood.

    Returns:
        Prompt template for the LLM.
    """
    return f"""
You are a librarian. Recommend 3 books from the library catalogue that match:

Genre: {genre}
Mood: {mood}

For each recommendation, include:
- Title
- Author
- One sentence explaining why it matches the mood.

Only recommend books that exist in our catalogue.
""".strip()




if __name__ == "__main__":
    mcp.run()