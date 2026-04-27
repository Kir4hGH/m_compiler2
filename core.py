import regex


class RegexCore:
    def __init__(self, reg, action_processor):
        """
        Инициализация ДМПА

        Args:
            regex: Регулярное выражение
            action_processor: Обработчик действий
        """
        self._pattern = regex.compile(reg)
        self._action_processor = action_processor

    def validate(self, input_string):
        match = regex.match(self._pattern, input_string)
        if not match:
            raise ValueError('Строка невалидна')
        self._action_processor.process(match)


class ActionProcessor:
    def __init__(self):
        """
        Класс обработки действий и построения кода
        """
        self.stack = []  # Стек для хранения лексем и кода
        self.op_stack = [] # Стек для хранения операций
        self.name_table = {}  # Таблица имён

    def process(self, match: regex.Match):
        names = match.captures('name')[::-1]
        ops = match.captures('op')
        name_await = False
        for op in ops:
            match op:
                case '=':
                    self.action_push_to_stack(names.pop())
                    self.op_stack.append(op)
                case '+':
                    if not name_await:
                        self.action_push_to_stack(names.pop())
                    self.action_cyclic_reduction(op)
                    self.op_stack.append(op)
                    name_await = False
                case '*':
                    if not name_await:
                        self.action_push_to_stack(names.pop())
                    self.action_cyclic_reduction(op)
                    self.op_stack.append(op)
                    name_await = False
                case '(':
                    self.op_stack.append(op)
                case ')':
                    if self.get_stack_top() in '+*':
                        self.action_push_to_stack(names.pop())
                    self.action_brackets_reduction()
                    name_await = True
        if len(names) == 1:
            self.action_push_to_stack(names.pop())
        self.action_cyclic_reduction('\1')

    # def do_action(self, action):
    #     """Выполнение действия"""
    #     match action:
    #         # case 1:
    #         #     self.action_add_to_buffer(symbol)
    #         case 2:
    #             self.action_push_to_stack(name)
    #         case 3:
    #             self.action_stack_parse(dpda.dpda_stack)
    #         case 4:
    #             self.action_brackets_reduction(dpda)
    #         case 5:
    #             self.action_cyclic_reduction(symbol, dpda)
    #         case _:
    #             raise NotImplementedError(f"Нет реализации для действия под номером {dpda_action}.")

    def get_result(self) -> tuple:
        """Возврат обработанных данных"""
        code = ''
        optimized_code = ''
        if len(self.stack) != 0:
            code = self.stack.pop()["value"]
            optimized_code = self._optimize(code)
        return self.name_table, code, optimized_code

    def reset(self):
        self.stack.clear()
        self.op_stack.clear()
        self.name_table.clear()

    """Действия"""

    def action_push_to_stack(self, name):
        if self._is_number(name):
            name = '=' + name
        self.stack.append(
            {'value': name,
             'level': 0})
        self._add_to_name_table(name)

    def action_stack_parse(self):
        """Взятие данных для построения кода"""
        op = self.op_stack.pop()
        Cr = self.stack.pop()
        Cl = self.stack.pop()
        self.stack.append(self._process_code(op, Cl, Cr))

    def action_brackets_reduction(self):
        """Обработка выражения в скобках"""
        while self.get_stack_top() != '(':
            self.action_stack_parse() # A3
        self.op_stack.pop() # Удаление скобки из магазинной памяти

    def action_cyclic_reduction(self, operator_a):
        """Циклическое выполнение приоритетных операторов"""
        operator_z = self.get_stack_top()
        while self._get_operator_priority(operator_z) >= self._get_operator_priority(operator_a):
            self.action_stack_parse() # A3
            operator_z = self.get_stack_top()

    """Вспомогательные методы"""

    def _add_to_name_table(self, token):
        # Добавление записи в таблицу имён
        info = 'Константа с плавающей точкой' if token[0] == '=' else 'Переменная с плавающей точкой'
        if token not in self.name_table:
            self.name_table[token] = ({
                'Номер': len(self.name_table),
                'Информация': f"{info}"
            })

    def _process_code(self, op, Cl, Cr):
        """Построение кода"""
        new_level = max(Cr['level'], Cl['level']) + 1

        match op:
            case "=":
                code = (f"LOAD {Cr['value']}"
                        f"\nSTORE {Cl['value']}")
            case "+":
                code = (f"{Cr['value']}"
                        f"\nSTORE ${new_level}"
                        f"\nLOAD {Cl['value']}"
                        f"\nADD ${new_level}")
            case "*":
                code = (f"{Cr['value']}"
                        f"\nSTORE ${new_level}"
                        f"\nLOAD {Cl['value']}"
                        f"\nMPY ${new_level}")
            case _:
                raise NotImplementedError(f"Нет реализации для действия \"{op}\"")
        return {'value': code,
                'level': new_level}

    @staticmethod
    def _optimize(code: str) -> str:

        # Правила 1-3
        code = regex.sub(r'\nSTORE (\$.*?)\nLOAD (.*?)\n(ADD|MPY) \1', r'\n\3 \2', code)

        # Правило 4
        prev_len = -1
        while len(code) != prev_len:
            prev_len = len(code)
            code = regex.sub(r'LOAD (.*?)\nSTORE (\$.*?)\n(LOAD(.|\n)*?)(ADD|MPY) \2',
                          r'\3\5 \1', code)

        return code

    @staticmethod
    def _is_number(value):
        try:
            float(value)
            return True
        except ValueError:
            return False

    def get_stack_top(self):
        return None if self.is_stack_empty() else self.op_stack[-1]
    def is_stack_empty(self):
        return len(self.op_stack) == 0

    @staticmethod
    def _get_operator_priority(op):
        match op:
            case None:
                return -1
            case _:
                operators = "(\1\0=+*"
                return operators.index(op)
