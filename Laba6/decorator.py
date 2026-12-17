def values_to_list(func):
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        return list(result.values())

    return wrapper
