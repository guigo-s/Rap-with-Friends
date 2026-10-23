"""Two saved keyboard bindings per lane, with conflict swapping."""
def validate_bindings(value, defaults, reserved):
    if not isinstance(value, list) or len(value) != 4:
        return [row[:] for row in defaults]
    flat = []
    for row in value:
        if not isinstance(row, list) or len(row) != 2:
            return [row[:] for row in defaults]
        for key in row:
            if type(key) is not int or not 0 < key < 2**31 or key in reserved:
                return [row[:] for row in defaults]
            flat.append(key)
    if len(set(flat)) != 8:
        return [row[:] for row in defaults]
    return [row[:] for row in value]


def rebind(bindings, lane, slot, key, reserved):
    if key in reserved or type(key) is not int or not 0 < key < 2**31:
        return False
    previous = bindings[lane][slot]
    for row in bindings:
        for index, current in enumerate(row):
            if current == key:
                row[index] = previous
    bindings[lane][slot] = key
    return True
