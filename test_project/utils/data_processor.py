# Python script to process data
def process(data):
    print("Processing data in Python...")
    return [x * 10 for x in data]

if __name__ == "__main__":
    my_data = [1, 2, 3]
    processed_data = process(my_data)
    print(f"Processed: {processed_data}")
