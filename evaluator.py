"""A mathematical expression evaluator."""

from enum import Enum
from collections import deque
from typing import Dict, List, Optional, Union

class ExpressionError(Exception):
    """Custom exception for expression-related errors."""
    pass

class Stack(deque):
    """A simple stack implementation using collections.deque."""
    def push(self, item: any) -> None:
        """Pushes an item onto the top of the stack."""
        self.append(item)

    def top(self) -> any:
        """Returns the top item of the stack without removing it."""
        return self[-1] if self else None

class Token:
    """Represents a token in a mathematical expression."""
    class Type(Enum):
        OPERATOR = 1
        VARIABLE = 2
        NUMBER = 3
        LPARENTHESIS = 4
        RPARENTHESIS = 5

    def __init__(self, token: str, token_type: Type, precedence: Optional[int] = None,
                 associativity: Optional[str] = None, optype: Optional[str] = None) -> None:
        """Initializes a Token instance."""
        self.token = token
        self.type = token_type
        self.precedence = precedence
        self.associativity = associativity
        self.optype = optype

class Lexer(list):
    """Performs tokenization of a mathematical expression."""
    operators = {
        '+': {"precedence": 0, "associativity": "L", "optype": "binary"},
        '-': {"precedence": 0, "associativity": "L", "optype": "binary"},
        '*': {"precedence": 1, "associativity": "L", "optype": "binary"},
        '/': {"precedence": 1, "associativity": "L", "optype": "binary"},
        '^': {"precedence": 2, "associativity": "R", "optype": "binary"},
        'u-': {"precedence": 3, "associativity": "R", "optype": "unary"}
    }

    def __init__(self, expression: str, variables: Dict[str, float]) -> None:
        """Initializes a Lexer instance."""
        super().__init__()
        self.expression = f"({expression})"
        self.variables = variables
        self.lex_pos = 0

    def lex(self) -> None:
        """Converts the expression into a list of tokens."""
        while self._next_token():
            pass

    def _next_token(self) -> bool:
        """Processes the next token in the expression."""
        if self.lex_pos >= len(self.expression):
            return False

        if self.expression[self.lex_pos].isspace():
            self.lex_pos += 1
            return True

        char = self.expression[self.lex_pos]
        if char in self.operators:
            operator = char
            if operator == '-' and (not self or self[-1].type in [Token.Type.OPERATOR, Token.Type.LPARENTHESIS]):
                operator = 'u-'
            op_attributes = self.operators[operator]
            self.append(Token(operator, Token.Type.OPERATOR,
                              op_attributes['precedence'],
                              op_attributes['associativity'],
                              op_attributes['optype']))
            self.lex_pos += 1
            return True
        elif char == "(":
            self.append(Token(char, Token.Type.LPARENTHESIS, -1))
            self.lex_pos += 1
            return True
        elif char == ")":
            self.append(Token(char, Token.Type.RPARENTHESIS, -1))
            self.lex_pos += 1
            return True
        elif char.isalpha():
            var = self._get_variable_name()
            self.append(Token(var, Token.Type.VARIABLE, -1))
            return True
        elif char.isdigit() or char == '.':
            num = self._get_number()
            self.append(Token(num, Token.Type.NUMBER, -1))
            return True
        raise ExpressionError(f"Invalid character in expression: {char}")

    def _get_variable_name(self) -> str:
        """Extracts a variable name from the expression."""
        var_chars = []
        while self.lex_pos < len(self.expression) and self.expression[self.lex_pos].isalpha():
            var_chars.append(self.expression[self.lex_pos])
            self.lex_pos += 1
        return ''.join(var_chars)

    def _get_number(self) -> str:
        """Extracts a number from the expression."""
        num_chars = []
        dot_seen = False
        while self.lex_pos < len(self.expression):
            char = self.expression[self.lex_pos]
            if char.isdigit():
                num_chars.append(char)
            elif char == '.':
                if dot_seen:
                    raise ExpressionError("Invalid number format")
                num_chars.append(char)
                dot_seen = True
            else:
                break
            self.lex_pos += 1
        return "".join(num_chars)

class PostFix(list):
    """Converts an infix expression to a postfix expression."""
    def to_postfix(self, tokens: List[Token]) -> None:
        """Converts a list of infix tokens to postfix."""
        stack = Stack()
        for token in tokens:
            if token.type in [Token.Type.VARIABLE, Token.Type.NUMBER]:
                self.append(token)
            elif token.type == Token.Type.LPARENTHESIS:
                stack.push(token)
            elif token.type == Token.Type.RPARENTHESIS:
                self.extend(self._pop_until_lparenthesis(stack))
            elif token.type == Token.Type.OPERATOR:
                self.extend(self._pop_until_higher_operator(stack, token))
                stack.push(token)

        while stack:
            self.append(stack.pop())

    def _pop_until_lparenthesis(self, stack: Stack) -> List[Token]:
        """Pops operators from the stack until a left parenthesis is found."""
        items = []
        while stack and stack.top().token != '(':
            items.append(stack.pop())
        if stack:
            stack.pop()  # Discard the left parenthesis
        return items

    def _pop_until_higher_operator(self, stack: Stack, op_token: Token) -> List[Token]:
        """Pops operators with higher or equal precedence from the stack."""
        items = []
        while (stack and stack.top().precedence is not None and
               stack.top().precedence >= op_token.precedence):
            items.append(stack.pop())
        return items

class Evaluator:
    """Evaluates a postfix expression."""
    def __init__(self, postfix_list: List[Token], variables: Dict[str, float]) -> None:
        """Initializes an Evaluator instance."""
        self.postfix_list = postfix_list
        self.variables = variables

    def evaluate(self) -> float:
        """Evaluates the postfix expression and returns the result."""
        stack = Stack()
        for token in self.postfix_list:
            if token.type == Token.Type.NUMBER:
                stack.push(float(token.token))
            elif token.type == Token.Type.VARIABLE:
                if token.token not in self.variables:
                    raise ExpressionError(f"Variable '{token.token}' not defined")
                stack.push(self.variables[token.token])
            elif token.type == Token.Type.OPERATOR:
                result = self._operate(token, stack)
                stack.push(result)
        if len(stack) != 1:
            raise ExpressionError("Invalid postfix expression")
        return stack.pop()

    def _operate(self, token: Token, stack: Stack) -> float:
        """Performs a unary or binary operation."""
        if token.optype == 'binary':
            if len(stack) < 2:
                raise ExpressionError("Invalid postfix expression")
            right_operand = stack.pop()
            left_operand = stack.pop()
            return self._operate_binary(token.token, left_operand, right_operand)
        elif token.optype == 'unary':
            if len(stack) < 1:
                raise ExpressionError("Invalid postfix expression")
            operand = stack.pop()
            return self._operate_unary(token.token, operand)
        raise ExpressionError(f"Unknown operator type: {token.optype}")

    def _operate_binary(self, operator: str, lvalue: float, rvalue: float) -> float:
        """Performs a binary operation."""
        lvalue, rvalue = float(lvalue), float(rvalue)
        if operator == '+':
            return lvalue + rvalue
        elif operator == '-':
            return lvalue - rvalue
        elif operator == '*':
            return lvalue * rvalue
        elif operator == '/':
            if rvalue == 0:
                raise ZeroDivisionError("Division by zero")
            return lvalue / rvalue
        elif operator == '^':
            return lvalue ** rvalue
        raise ExpressionError(f"Unknown binary operator: {operator}")

    def _operate_unary(self, operator: str, operand: float) -> float:
        """Performs a unary operation."""
        operand = float(operand)
        if operator == 'u-':
            return -operand
        raise ExpressionError(f"Unknown unary operator: {operator}")

class ExpressionProcessor:
    """Encapsulates the lexer, postfix converter, and evaluator."""
    def __init__(self, variables: Optional[Dict[str, float]] = None) -> None:
        """Initializes an ExpressionProcessor instance."""
        self.variables = {} if variables is None else variables

    def calculate(self, expression: str) -> float:
        """Calculates the value of a mathematical expression."""
        if not expression:
            raise ExpressionError("Empty expression")
        lx = Lexer(expression, self.variables)
        lx.lex()
        px = PostFix()
        px.to_postfix(lx)
        ex = Evaluator(px, self.variables)
        return ex.evaluate()
