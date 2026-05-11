def paginate(query, page, per_page):
    total_count = query.count()

    if per_page == "all":
        query = query.all()
    else:
        query = query.limit(per_page).offset((page - 1) * per_page).all()

    return {
        "count": total_count,
        "pages": {
            "next": page + 1 if page * per_page < total_count else None,
            "previous": page - 1 if page > 1 else None,
            "current": page,
            "numPages": (total_count + per_page - 1) // per_page,
            "perPage": per_page,
        },
        "results": query,
    }
