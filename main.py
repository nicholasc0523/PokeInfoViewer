import requests
import json
import random


def default_form(pokemon):
    choice = random.randrange(0, 168)
    forms = {'deoxys': ['normal','attack','defense', 'speed'],
             'wormadam': ['plant', 'sandy', 'trash'],
             'giratina': ['altered', 'origin'],
             'shaymin': ['land', 'sky'],
             'basculin': ['red-striped', 'blue-striped', 'white-striped'],
             'tornadus': ['incarnate', 'therian'],
             'thundurus': ['incarnate', 'therian'],
             'landorus': ['incarnate', 'therian'],
             'enamorus': ['incarnate', 'therian'],
             'keldeo': ['ordinary', 'resolute'],
             'meloetta': ['aria', 'pirouette'],
             'meowstic': ['male', 'female'],
             'aegislash': ['shield', 'blade'],
             'pumpkaboo': ['small', 'medium', 'large', 'jumbo'],
             'gourgeist': ['small', 'medium', 'large', 'jumbo'],
             'zygarde': ['10', '50', 'complete'],
             'lycanroc': ['midday', 'midnight', 'dusk'],
             'wishiwashi': ['solo', 'school'],
             'oricorio': ['baile', 'pom-pom', 'pau', 'sensu'],
             'minior': ['red-meteor', 'orange-meteor', 'yellow-meteor',
                        'green-meteor', 'blue-meteor', 'indigo-meteor',
                        'violet-meteor'],
             'mimikyu': ['disguised', 'busted'],
             'toxtricity': ['amped', 'low-key'],
             'eiscue': ['ice', 'noice'],
             'indeedee': ['male', 'female'],
             'morpeko': ['full-belly', 'hangry'],
             'urshifu': ['single-strike', 'rapid-strike'],
             'basculegion': ['male', 'female'],
             'oikologne': ['male', 'female'],
             'maushold': ['family-of-four', 'family-of-three'],
             'squawkabilly': ['green-plumage', 'blue-plumage',
                              'yellow-plumage', 'white-plumage'],
             'palafin': ['zero', 'hero'],
             'tatsugiri': ['curly', 'droopy', 'stretchy'],
             'dudunsparce': ['two-segment', 'three-segment']}

    if pokemon in forms:
        n = len(forms[pokemon])
        q = 168 // n
        index = choice // q
        return f"{pokemon}-{forms[pokemon][index]}"
    return None

def get_request(endpoint, subject, attempt=1):
    api_urls = {'pokemon': 'https://pokeapi.co/api/v2/pokemon/',
                 'ability': 'https://pokeapi.co/api/v2/ability/',
                 'type': 'https://pokeapi.co/api/v2/type/',
                 'move': 'https://pokeapi.co/api/v2/move/'}
    headers = {'user-agent': 'pokeinfoviewer/1.0'}

    try:
        r = requests.get(api_urls[endpoint] + subject, headers=headers)
    except TypeError:
        return None

    if r.status_code != 200:
        if (r.status_code == 400 or 404) and (endpoint == 'pokemon' and attempt < 2):
            second_attempt = get_request(endpoint, default_form(subject), attempt + 1)
            return second_attempt
        elif r.status_code >= 500:
            print("There's been a problem with the API. :(")
        else:
            print(f"{endpoint.capitalize()} not found.")
        return None

    data = json.loads(r.text)
    return data

def select_pokedata(data, option):
    selected_data = []
    selected_dict = {}
    match option:
        case 1:
            for i in data['abilities']:
                selected_dict[i['ability']['name']] = i['is_hidden']
            return selected_dict
        case 2:
            for i in data['types']:
                selected_data.append(i['type']['name'])
            return selected_data
        case 3:
            for i in data['stats']:
                selected_data.append(str(i['base_stat']))
            return selected_data
    return data['name']

def format_generation(ability):
    decimal_gen = 0
    roman_numerals = {'i': 1, 'v': 5, 'x': 10}
    suffix = ability['generation']['name'].split("-")[1]

    if len(suffix) != 2:
        for char in suffix:
            decimal_gen += roman_numerals[char]
    else:
        for char in range(len(suffix)):
            if char == 0 and suffix[char] == 'i':
                decimal_gen -= roman_numerals[suffix[char]]
            else:
                decimal_gen += roman_numerals[suffix[char]]

    return decimal_gen

def generate_matchups(p_type, stance):
    matchups = []
    for i in p_type['damage_relations'][stance]:
        matchups.append(i['name'].capitalize())
    return matchups


def main():
    start = 0
    print("Are you here to learn about Pokemon, Abilities, Types, or Moves?")
    print("==============\n1) Pokemon\n2) Abilities\n" +
          "3) Types\n4) Moves\n==============")
    while not 5 > start > 0:
        try:
            start = int(input("-> "))
        except ValueError:
            print("Selection unclear, please select a valid option.")

    match start:
        case 1:
            while True:
                pokemon = (str(input("\nPlease enter a Pokemon "
                                   + "(by name or number) that "
                                   + "you'd like to learn more about: ")))
                pokemon_data = get_request('pokemon', pokemon.lower())
                if pokemon_data is not None:
                    break
            pokemon_name = pokemon_data['name'].capitalize()
            if not any(char.isalpha() for char in pokemon):
                print("You chose " + pokemon_name + "!\n")
            else:
                print("")

            while True:
                print("What would you like to know about ", pokemon_name, "?", sep="")
                print("=====================\n1) Possible Abilities\n" +
                      "2) Types\n3) Base Stats\n=====================")
                try:
                    selection = int(input("-> "))
                except ValueError:
                    print("Selection unclear, please enter a valid option.")
                    selection = 5
                if 4 > selection > 0:
                    break

            pokemon_info = select_pokedata(pokemon_data, selection)
            match selection:
                case 1:
                    c = 1
                    for ability, is_hidden in pokemon_info.items():
                        if not is_hidden:
                            print(f"Ability Slot {c} | {ability.capitalize()}")
                        else:
                            print(f"Hidden Ability | {ability.capitalize()}")
                        c += 1
                case 2:
                    if len(pokemon_info) == 1:
                        print(f"{pokemon_name} is a " +
                              f"{pokemon_info[0].capitalize()}-type.")
                    else:
                        pokemon_info = [item.capitalize() for item in pokemon_info]
                        print(f"{pokemon_name} is a " +
                              f"{"/".join(pokemon_info)}-type.")
                case 3:
                    stats = ['HP', 'Atk', 'Def', 'SpA', 'SpD', 'Spe']
                    for stat, amount in zip(stats, pokemon_info):
                        print(f"{stat}: {amount}")
        case 2:
            while True:
                ability = str(input("\nPlease enter an ability that "
                                    + "you'd like to learn more about: "))
                ability_data = get_request('ability', ability.lower())
                if ability_data is not None:
                    break

            ability_name = ability_data['name'].capitalize()
            converted_gen = format_generation(ability_data)

            try:
                ability_effect = ability_data['effect_entries'][2]['short_effect']
            except IndexError:
                ability_effect = ability_data['effect_entries'][1]['short_effect']

            print("\n~~~~ " + ability_name + " ~~~~")
            print(f"=======================\n"
                  f"Debut  |  Generation {converted_gen}\n"
                  f"Effect |  {ability_effect}")
        case 3:
            while True:
                p_type = str(input("\nPlease enter a type that "
                                    + "you'd like to learn more about: "))
                type_data = get_request('type', p_type.lower())
                if type_data is not None:
                    break

            advantages = generate_matchups(type_data, 'double_damage_to')
            disadvantages = generate_matchups(type_data, 'half_damage_to')
            resistances = generate_matchups(type_data, 'half_damage_from')
            weaknesses = generate_matchups(type_data, 'double_damage_from')

            type_name = type_data['name'].capitalize()
            print("\n+++++ " + type_name + " +++++")
            print(f"---------------------\n"
                  f"|     Offensive     |\n"
                  f"---------------------\n"
                  f"Super effective    =>  {", ".join(advantages)}\n"
                  f"Not very effective =>  {", ".join(disadvantages)}\n"
                  f"---------------------\n"
                  f"|     Defensive     |\n"
                  f"---------------------\n"
                  f"Strong against =>  {", ".join(resistances)}\n"
                  f"Weak against   =>  {", ".join(weaknesses)}\n")
        case 4:
            while True:
                move = str(input("\nPlease enter a move that "
                                    + "you'd like to learn more about: "))
                move_data = get_request('move', move.lower())
                if move_data is not None:
                    break
            move_name = move_data['name'].capitalize()
            print("\n~~~ " + move_name + " ~~~")
            print(f"==================\n"
                  f"Type  |  {move_data['type']['name'].capitalize()}\n"
                  f"Power |  {move_data['power']}\n"
                  f"Acc.  |  {move_data['accuracy']}\n"
                  f"PP    |  {move_data['pp']}\n"
                  f"==================")


if __name__ == "__main__":
    main()