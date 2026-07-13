from fuzzywuzzy import fuzz
from fuzzywuzzy import process


def response(input_message):
    message = input_message.lower()

    if (fuzz.token_sort_ratio(message, 'hvala') > 50):
        return 'nistaa :)'
    elif (fuzz.token_sort_ratio(message, 'srecan rodjendan') > 50):
        return 'hvalaa'
    elif (fuzz.token_sort_ratio(message, 'sta radis') > 50):
        return 'nista, ti'
    elif (fuzz.token_sort_ratio(message, 'cao') > 50):
        return 'Caoo'
    elif (fuzz.token_sort_ratio(message, 'hahahhahah') > 50):
        return 'haha, smeh'.lower()
    else:
        return 'pozz'