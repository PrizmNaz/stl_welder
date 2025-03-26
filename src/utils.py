# Функции для анализа углов (оставлены как свободные функции)
def get_angle_sequence(segments: list) -> list:
    angle_seq = []
    if not segments:
        return angle_seq
    first_seg = segments[0]
    angle_seq.append(first_seg[1][5])
    for seg in segments:
        if seg[0] == 'line':
            angle_seq.append(seg[1][5])
            angle_seq.append(seg[2][5])
        elif seg[0] == 'arc':
            angle_seq.append(seg[1][5])
            angle_seq.append(seg[2][5])
            angle_seq.append(seg[3][5])
    return angle_seq

def analyze_turns(angle_seq: list) -> tuple:
    def delta_angle(a, b):
        d = (b - a + 180) % 360 - 180
        return d

    cumulative = 0
    max_positive = 0
    max_negative = 0
    for i in range(1, len(angle_seq)):
        d = delta_angle(angle_seq[i - 1], angle_seq[i])
        cumulative += d
        if cumulative > max_positive:
            max_positive = cumulative
        if cumulative < max_negative:
            max_negative = cumulative
    overall_turn = cumulative
    return max_positive, max_negative, overall_turn