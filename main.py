from compiler import StringCompiler

def main():
    with open('input.txt', 'r', encoding='utf-8') as f:
        input_string = f.read()
    print(input_string + '\n')

    regular_expression = (r'^\s*(?P<name>[A-Za-z_][A-Za-z_0-9]*)\s*(?P<op>=)'
                          r'\s*(?P<expr>(?:(?P<name>[A-Za-z_][A-Za-z_0-9]*)|(?P<name>\d+(?:\.\d*)?(?:[eE][+\-]?\d+)?)'
                          r'|\s*(?P<op>\()\s*(?P>expr)\s*(?P<op>\))\s*)(?:\s*(?P<op>[+*])\s*(?P>expr))*)\s*$')

    compiler = StringCompiler(regular_expression)

    result = compiler.compile(input_string)
    with open('output.txt', 'w', encoding='utf-8') as f:
        output = 'Таблица имён:\n'
        for key, value in result[0].items():
            output += f'{value["Номер"]}: Идентификатор: {key} - {value["Информация"]}\n'
        output += '\nНеоптимизированный код:\n' + result[1] + '\n'
        output += '\nОптимизированный код:\n' + result[2] + '\n'

        f.write(f'{output}')
        print(output)
    try:
        pass
    except Exception as e:
        print(f"Ошибка работы программы: {e}")
        with open('output.txt', 'w', encoding='utf-8') as f:
            f.write(str(e))

if __name__ == '__main__':
    main()


