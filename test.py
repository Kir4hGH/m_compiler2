import regex
from typing import Tuple, Optional


class Stack:
    """Стек для хранения операторов и операндов"""

    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        return self._items.pop() if self._items else None

    def peek(self):
        return self._items[-1] if self._items else None

    def is_empty(self):
        return len(self._items) == 0

    def size(self):
        return len(self._items)


class Compiler:
    def __init__(self):
        # Таблица символов
        self.symtab = {}
        # Стек операторов
        self.ops = Stack()
        self.ops.push('(')
        # Стек для промежуточных результатов
        self.stack = Stack()
        # Стек для отслеживания скобок
        self.bracket_stack = Stack()
        # Сгенерированный код
        self.code = ""
        # Счетчик временных переменных
        self.temp_counter = 0

        # Регулярное выражение
        self.pattern = regex.compile(r'^\s*(?P<var_name>(?P<token>[A-Za-z_][a-zA-Z0-9_]*))\s*(?P<token>=)'
                       r'\s*(?P<expr>(?:(?P<token>[A-Za-z_][a-zA-Z0-9_]*)|(?P<token>\d+(?:\.\d*)?(?:[eE][+\-]?\d+)?)'
                       r'|(?P<token>\()(?P>expr)(?P<token>\)))(?:\s*(?P<token>[+*])\s*(?P>expr))*)\s*$')

    def validate(self, expr: str) -> Tuple[bool, Optional[dict]]:
        """Проверяет корректность входного выражения"""
        # Проверка соответствия шаблону
        match = self.pattern.match(expr)
        if not match:
            return False, None

        # Получаем все токены с именем 'tok'
        print("\nВсе токены:")
        all_tokens = match.captures('token')
        #for i, token in enumerate(all_tokens):
        #    print(f"  [{i}] '{token}'")

        # Также получаем var и expr
        var_name = match.group('var_name')
        expr_part = match.group('expr')

        # Извлечение идентификаторов и констант из выражения
        ids = set()
        consts = set()

        for token in all_tokens:
            if regex.match(r'^[A-Za-z_]', token):
                ids.add(token)
            elif regex.match(r'^\d', token):
                consts.add(token)

        # Извлечение компонентов выражения
        return True, {
            #'var': var_name,  # переменная
            #'expr': expr_part,  # Выражение
            'ids': ids,  # Идентификаторы
            'consts': consts,  # Константы
            'all_tokens': all_tokens  # Все токены в порядке появления
        }

    def compile(self, expression: str):
        """Основной метод компиляции"""
        # Валидация входного выражения
        valid, data = self.validate(expression)
        if not valid:
            return None, None, "Неверный формат выражения"

        try:
            # Инициализация компиляции
            #var = data['all_tokens'][0]
            #self.symtab[var] = "variable"  # Добавляем переменную
            #self.stack.push((var, 0))  # Помещаем в стек

            # Обработка токенов из all_tokens
            processing_tokens = []
            for i, token in enumerate(data['all_tokens']):
                # Пропускаем имя переменной и оператор '='
                #if i == 0:
                #    continue

                if token == '=':
                    processing_tokens.append(('op', '='))
                    #continue
                elif token == '+':
                    processing_tokens.append(('op', '+'))
                elif token == '*':
                    processing_tokens.append(('op', '*'))
                elif token == '(':
                    processing_tokens.append(('(', '('))
                elif token == ')':
                    processing_tokens.append((')', ')'))
                elif regex.match(r'^[A-Za-z_]', token):
                    processing_tokens.append(('id', token))
                elif regex.match(r'^\d', token):
                    processing_tokens.append(('const', token))

            # Обработка токенов
            for token_type, value in processing_tokens:
                if token_type == 'id':
                    # Обработка идентификатора
                    if value not in self.symtab:
                        self.symtab[value] = "variable"
                    self.stack.push((value, 0))
                elif token_type == 'const':
                    # Обработка константы
                    if value not in self.symtab:
                        self.symtab[value] = "const"
                    self.stack.push((value, 0))
                elif token_type == 'op':
                    # Обработка оператора
                    self._process_operator(value)
                elif token_type == '(':
                    # Открывающая скобка
                    self.ops.push('(')
                    self.bracket_stack.push('(')
                elif token_type == ')':
                    # Закрывающая скобка
                    self._flush_operators()

            # Генерация присваивания и завершение
            #self._process_operator('=')
            self._finalize()

            # Формирование результатов
            table = [(k, v) for k, v in self.symtab.items()]
            raw = self.code.strip()
            opt = self._optimize(raw)  # Оптимизация кода
            return table, raw, opt

        except Exception as e:
            return None, None, f"Ошибка: {e}"

    def _process_operator(self, op: str):
        """Обрабатывает оператор с учетом приоритетов"""
        if op == ')':
            return self._flush_operators()

        # Приоритеты операторов
        priority = {'=': 0, '+': 1, '*': 2}

        # Выполнение операторов с более высоким приоритетом
        while not self.ops.is_empty() and self.ops.peek() != '(':
            top = self.ops.peek()
            if priority.get(top, -1) < priority.get(op, -1):
                break
            self.ops.pop()
            self._execute(top)

        # Помещение текущего оператора в стек
        if op != ')':
            self.ops.push(op)

    def _flush_operators(self):
        """Обрабатывает операторы до встречи открывающей скобки"""
        if self.ops.is_empty():
            raise SyntaxError("Непарная ')'")

        # Выполнение всех операторов до '('
        while not self.ops.is_empty() and self.ops.peek() != '(':
            self._execute(self.ops.pop())

        # Проверка корректности скобок
        if self.ops.is_empty():
            raise SyntaxError("Непарная ')'")
        self.ops.pop()

        if not self.bracket_stack.is_empty():
            self.bracket_stack.pop()
        else:
            raise SyntaxError("Непарная ')'")

    def _execute(self, op: str):
        """Генерирует код для операции"""
        if op == '+':
            self._gen_add()
        elif op == '*':
            self._gen_mul()
        elif op == '=':
            self._gen_assign()

    def _gen_add(self):
        """Генерация кода для сложения"""
        if self.stack.size() < 2:
            return
        r = self.stack.pop()
        l = self.stack.pop()
        tmp = max(r[1], l[1]) + 1
        code = f"{r[0]}\nSTORE ${tmp}\nLOAD {l[0]}\nADD ${tmp}"
        self.stack.push((code, tmp))

    def _gen_mul(self):
        """Генерация кода для умножения"""
        if self.stack.size() < 2:
            return
        r = self.stack.pop()
        l = self.stack.pop()
        tmp = max(r[1], l[1]) + 1
        code = f"{r[0]}\nSTORE ${tmp}\nLOAD {l[0]}\nMPY ${tmp}"
        self.stack.push((code, tmp))

    def _gen_assign(self):
        """Генерация кода для = """
        if self.stack.size() < 2:
            return
        r = self.stack.pop()
        l = self.stack.pop()
        cmd = f"LOAD {r[0]}\nSTORE {l[0]}"
        self.code = cmd if not self.code else f"{self.code}\n{cmd}"

    def _finalize(self):
        """Завершает компиляцию"""
        if not self.bracket_stack.is_empty():
            raise SyntaxError("Незакрытая '('")

        # Выполнение оставшихся операторов
        while not self.ops.is_empty() and self.ops.peek() != '(':
            self._execute(self.ops.pop())

    def _optimize(self, code: str) -> str:
        """Оптимизирует сгенерированный код"""
        if not code:
            return code

        # Подготовка строк кода с метками оптимизации
        lines = []
        for line in code.strip().splitlines():
            if line:
                lines.append([line.strip(), False])

        changed = True
        while changed:
            changed = False
            i = 0

            while i < len(lines) - 2:
                cmd1, cmd2, cmd3 = lines[i][0], lines[i + 1][0], lines[i + 2][0]
                p1, p2, p3 = cmd1.split(), cmd2.split(), cmd3.split()

                # Паттерн 1
                if (p1[0] == "STORE" and p2[0] == "LOAD" and
                        p3[0] in ("ADD", "MPY") and p1[1] == p3[1]):
                    lines[i + 2][0] = f"{p3[0]} {p2[1]}"
                    del lines[i:i + 2]
                    changed = True
                    continue

                # Паттерн 2
                if (p1[0] == "LOAD" and p2[0] == "STORE" and
                        p3[0] == "LOAD"):
                    target = p2[1]
                    j = i + 3
                    while j < len(lines) and not lines[j][0].endswith(target):
                        j += 1
                    if j < len(lines):
                        op_name = lines[j][0].split()[0]
                        lines[j][0] = f"{op_name} {p1[1]}"
                        del lines[i:i + 2]
                        changed = True
                        continue

                # Паттерн 3
                if (not lines[i][1] and p1[0] == "LOAD" and
                        p2[0] in ("ADD", "MPY")):
                    target = p2[1]
                    j = i + 2
                    while j < len(lines) and not lines[j][0].endswith(target):
                        j += 1
                    if j < len(lines):
                        lines[i] = [f"LOAD {target}", True]
                        lines[i + 1] = [f"{p2[0]} {p1[1]}", False]
                        changed = True

                i += 1

        # Формирование оптимизированного кода
        optimized = [cmd[0].strip() for cmd in lines]
        return "\n".join(optimized)

    def reset(self):
        """Сброс состояния компилятора"""
        self.__init__()


def test():
    compiler = Compiler()
    tests = [
        "res_ult = (var1 * 3.14e+2 * 3.14e2 + (temp + 273.15)) * coeff * (x * y + z)",
        "var = a * (b + c * (d + e))",
        "x + 1 = 13",
        "a (= b + c)(",
    ]

    for expr in tests:
        print(f"\n{'_' * 60}")
        print(f"Выражение: {expr}")
        table, raw, opt = compiler.compile(expr)

        if table is None:
            print(f"Ошибка: {opt}")
        else:
            print("Таблица имен:")
            for name, typ in table:
                print(f"  {name}: {typ}")
            print(f"\nКод:\n{raw}")
            print(f"\nОптимизированный:\n{opt}")

        compiler.reset()


if __name__ == "__main__":
    test()