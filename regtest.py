import regex as re
string = 'tree = ((leaf1+leaf2)+(leaf3*15.04)+2)'
# pattern = re.compile(r"\s*(?P<var_name>[a-zA-Z_][a-zA-Z0-9_]+)\s*=\s*"
#                      r"(?P<operand>(?P=var_name)|(?P<const>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?))\s*(?:(?P<op>[+*])(?P=operand))*\s*")

# pattern = re.compile(r"\s*(?P<var_name>[a-zA-Z_][a-zA-Z0-9_]*)\s*=\s*"
#                        r"(?:([a-zA-Z_][a-zA-Z0-9_]*)|(\d+(?:\.\d+)?(?:[eE][+-]?\d+)?))\s*"
#         r"(?:(?P<op>[+*])(?:([a-zA-Z_][a-zA-Z0-9_]*)|(\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)))*\s*")

pattern = re.compile(r'^\s*(?P<name>[A-Za-z_][A-Za-z_0-9]*)\s*(?P<op>=)'
                          r'\s*(?P<expr>(?:(?P<name>[A-Za-z_][A-Za-z_0-9]*)|(?P<name>\d+(?:\.\d*)?(?:[eE][+\-]?\d+)?)'
                          r'|(?P<op>\(\s*)(?P>expr)(?P<op>\)\s*))(?:\s*(?P<op>[+*])\s*(?P>expr))*)\s*$')
match = re.match(pattern, string)
if match:
    for group in match.groups():
        print(group)