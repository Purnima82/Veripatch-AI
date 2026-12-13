def merge_slots(slots):
    result = [slots[0]]
    for start, end in slots[1:]:
        last = result[-1]
        if start < last[1]:
            last[1] = end
        else:
            result.append([start, end])
    return result
