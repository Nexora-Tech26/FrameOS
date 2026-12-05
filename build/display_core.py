"""Pure helpers for display preferences; preserve unrelated Mutter flags."""
def merge_feature(current,feature,enabled,supported):
    current=list(current)
    if feature not in supported:
        raise ValueError('This compositor does not advertise '+feature)
    if enabled:
        return current if feature in current else current+[feature]
    return [v for v in current if v!=feature]
def scale_label(value):
    return str(round(float(value)*100))+'%'
