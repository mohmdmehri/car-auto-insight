def english_to_persian_replace(text):
    digits = "0123456789"
    persian_digits = "۰۱۲۳۴۵۶۷۸۹"
    for en, fa in zip(digits, persian_digits):
        text = text.replace(en, fa)
    return text


def persian_to_english_replace(text):
    digits = "0123456789"
    persian_digits = "۰۱۲۳۴۵۶۷۸۹"
    for en, fa in zip(digits, persian_digits):
        text = text.replace(fa, en)
    return text


def format_column_name(df):
    rename_mapping = {}
    for column_name in list(df.keys()):
        if len(column_name.split("_")) > 1:
            formatted_name = " ".join([word.title() for word in column_name.split("_")])

        else:
            formatted_name = column_name.title()

        rename_mapping[column_name] = formatted_name
    return rename_mapping
