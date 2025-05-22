import csv
from dog import Dog
from cat import Cat
from fish import Fish
from bird import Bird

file_path = 'pets.csv'
def read_pets_csv(file_path):
    pets = []

    with open(file_path, 'r') as file:
        for line in file:
            row = line.strip().split(',')

            pet_type = row[0]
            name = row[1]
            birthdate = row[2]
            breed_or_type = row[3]  # Generic name to accommodate all pet types
            color = row[4]

            if pet_type == 'Dog':
                pets.append(Dog(name, birthdate, breed_or_type, color))
            
            elif pet_type == 'Cat':
                pets.append(Cat(name, birthdate, breed_or_type, color))
            
            elif pet_type == 'Fish':
                pets.append(Fish(name, birthdate, breed_or_type, color))
            
            elif pet_type == 'Bird':
                pets.append(Bird(name, birthdate, breed_or_type, color))
    return pets


    # with open(file_path, newline='') as csvfile:
    #     reader = csv.reader(csvfile)

    #     for row in reader:
    #         pet_type = row[0]
    #         name = row[1]
    #         birthdate = row[2]

    #         if pet_type == 'Dog':
    #             breed = row[3]
    #             color = row[4]
    #             pets.append(Dog(name, birthdate, breed, color))
            
    #         elif pet_type == 'Cat':
    #             breed = row[3]
    #             color = row[4]
    #             pets.append(Cat(name, birthdate, breed, color))
            
    #         elif pet_type == 'Fish':
    #             fish_type = row[3]
    #             color = row[4]
    #             pets.append(Fish(name, birthdate, fish_type, color))
            
    #         elif pet_type == 'Bird':
    #             bird_type = row[3]
    #             color = row[4]
    #             pets.append(Bird(name, birthdate, bird_type, color))
    # return pets


def main():
    pets = read_pets_csv('pets.csv')

    total_pets = len(list(csv.reader(open('pets.csv'))))
    
    # Check if the length of the list is equal to the expected number of pets
    if len(pets) == total_pets:
        print("\nSuccessfully created pet objects for all pets in the CSV file.\n ")
    else:
        print("Error: Number of pets in the list does not match the number of pets in the CSV file.\n")

    for pet in pets:
        print(pet.display_info())

        
if __name__ == "__main__":
    main()