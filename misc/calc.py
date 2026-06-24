def main():
    x=(float(input("Enter x: ")))
    y=(float(input("Enter y: ")))
    print("x squared is", square(x))
    print("y squared is", square(y))

def square(n):
    return n * n


if __name__ == '__main__':
    main()