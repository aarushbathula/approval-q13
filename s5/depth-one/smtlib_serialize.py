"""Remove unary associative applications in Z3's SMT-LIB export, no cuts."""
import re

def portable(text):
    tokens=re.findall(r';[^\n]*|"(?:""|[^"])*"|\(|\)|[^\s()]+',text)
    index=0
    def term():
        nonlocal index
        token=tokens[index]; index+=1
        if token!='(': return token
        children=[]
        while tokens[index]!=')': children.append(term())
        index+=1
        if len(children)==2 and children[0] in ('+','*','and','or'): return children[1]
        return '('+' '.join(children)+')'
    output=[]
    while index<len(tokens):
        if tokens[index].startswith(';'): index+=1
        else: output.append(term())
    return '\n'.join(output)+'\n'
