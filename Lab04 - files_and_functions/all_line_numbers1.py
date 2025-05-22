# #Omyaasree Balaji
# #Lab-4 Files And Functions
# #CS110    



# def line_processor(file):

#     line_number = 1

#     for line in file:

#         print(f"{line_number}: ", line)

#         line_number += 1 



# def main():
    
#     file_name = input("Enter the name of the file: ")
    
#     file = open(file_name, 'a')
    
#     line_processor(file)
    

# main()


def line_processor(file):
    line_number = 1
    
    for line in file:
        print(f"{line_number}: ", line)
        line_number += 1

def main():
    file_name = input("Enter the name of the file: ")
    
    file = open(file_name, 'r')
    
    line_processor(file)

if __name__ == "__main__":
    main()
