def get_child_info():
    print("--- Playground Companion - Child Info Entry ---")
    
    # Get and validate child's name
    name = input("Enter the child's name: ").strip()
    while not name:
        print("Name cannot be empty. Please enter a valid name.")
        name = input("Enter the child's name: ").strip()
        
    # Get and validate child's age
    while True:
        age_str = input(f"Enter {name}'s age: ").strip()
        try:
            age = int(age_str)
            if age < 0 or age > 18:
                print("Please enter a realistic age between 0 and 18.")
            else:
                break
        except ValueError:
            print("Invalid input. Please enter a valid integer for age.")
            
    print(f"\nSuccessfully registered: {name} (Age: {age})")
    return {"name": name, "age": age}

if __name__ == "__main__":
    child = get_child_info()
