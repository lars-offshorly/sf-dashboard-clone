def get_model_columns(model):
    try:
        return [column.name for column in model.__table__.columns]
    except AttributeError:
        return []
