Python 3.13.1 (tags/v3.13.1:0671451, Dec  3 2024, 19:06:28) [MSC v.1942 64 bit (AMD64)] on win32
Type "help", "copyright", "credits" or "license()" for more information.
>>> def convert_temperature(value, unit):
...     if unit.lower() == "c":
...         return (value * 9/5) + 32, "Fahrenheit"
...     elif unit.lower() == "f":
...         return (value - 32) * 5/9, "Celsius"
...     else:
...         return None, None
... 
... if __name__ == "__main__":
...     temp = float(input("Enter temperature: "))
...     unit = input("Enter unit (C/F): ")
...     result, converted_unit = convert_temperature(temp, unit)
...     if result is not None:
...         print(f"Converted: {result:.2f}° {converted_unit}")
...     else:
...         print("Invalid unit entered!")
... 
SyntaxError: invalid syntax
