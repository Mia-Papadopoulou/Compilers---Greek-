#MARIA PAPADOPOULOU 
#A.M. 4920
import sys

lx_types = []   #list for token types
lx_values = []  #list for token values
lx_lines = []   #list for token's line number
line = 1        #global line counter

current_index = 0

label = 1           #variable for genQuad() -> increments
tempCounter = 0     #variable for newTemp() -> gets next available variable name
quads = []          #list of quads for intermediate code
entities = []       #list of entities for symbol table
scopes = []         #list of scopes for symbol table

arg = sys.argv[1]  #get file name from command line argument
filename = arg.split('.gr')[0]                      #get file name from path
intermediate_code_file_name = filename + '.int'     #intermediate code file name
intermediate_code_file = open(intermediate_code_file_name, 'w+', encoding='utf-8') #open file for writing
symbol_table_file_name = filename + '.sym'          #symbol table file name
symbol_table_file = open(symbol_table_file_name, 'w+', encoding='utf-8')           #open file for writing
final_code_file_name = filename + '.asm'            #final code file name
final_code_file = open(final_code_file_name, 'w+', encoding='utf-8')               #open file for writing

#check if file is given as argument
if len(sys.argv) < 2:
    print("please give a file as argument.")    #error message
    sys.exit(1) #end program

#read file content
with open(sys.argv[1], 'r', encoding='utf-8') as file:
    code = file.read()  #store file content in variable 'code'     

#definition of keywords, operators, and separators
KEYWORDS = {'πρόγραμμα', 'δήλωση', 'εάν', 'τότε', 'αλλιώς', 'εάν_τέλος', 'επανάλαβε', 'μέχρι', 'όσο', 'όσο_τέλος', 'για', 'έως', 'με_βήμα', 'για_τέλος', 'διάβασε', 'γράψε', 'συνάρτηση', 'διαδικασία', 'διαπροσωπεία', 'είσοδος', 'έξοδος', 'αρχή_συνάρτησης', 'τέλος_συνάρτησης', 'αρχή_διαδικασίας', 'τέλος_διαδικασίας', 'αρχή_προγράμματος', 'τέλος_προγράμματος', 'ή', 'και', 'όχι', 'εκτέλεσε'}
ADD_OPERATORS = {'+', '-'}
MUL_OPERATORS = {'*', '/'}
GROUP_SYMBOLS = {'(', ')', '[', ']'}
DELIMETERS = {';', ','}
ASSIGNMENT = {':='}
REL_OPERATORS = {'<', '>', '=', '<=', '>=', '<>'}
COMMENT_SEPERATORS = {'{', '}'}
REFERENCE = {'%'}
GREEK_VOWELS_TONOS = {'ά', 'έ', 'ή', 'ί', 'ό', 'ύ', 'ώ'}

#recognize characters
def is_letter(char):
    return ('a' <= char <= 'z') or ('A' <= char <= 'Z') or ('α' <= char <= 'ω') or ('Α' <= char <= 'Ω') or char in GREEK_VOWELS_TONOS

#recognize digits
def is_digit(char):
    return '0' <= char <= '9'

#check identifier's length (<= 30 characters)
def is_valid_identifier(identifier):
    return len(identifier) <= 30

#error messages with line
def lexer_error(message):
    print(f"ERROR (line {line}): {message}")
    sys.exit(1)

#lexical analyzer
#proces 'code' string character by character
def lexer():
    global line
    i = 0
    #Parse the elements of code
    while i < len(code):
        c = code[i] 

        #skip whitespaces (spaces, tabs, newlines)
        if c in (' ', '\t', '\n'):
            #check for new line
            if c == '\n':
                line += 1
            i += 1
            continue

        #keyword or identifier
        if is_letter(c):
            string = "" 
            #built string
            while i < len(code) and (is_letter(code[i]) or is_digit(code[i]) or code[i] == '_'):
                string += code[i]
                i += 1
            #check string's length <= 30
            if not is_valid_identifier(string):
                lexer_error(f"String '{string}' exceeds 30 letters or numbers.")
            #determine if string is keyword or identifier
            if string in KEYWORDS:
                lx_types.append('KEYWORD')
                lx_values.append(string)
                lx_lines.append(line)
            else:
                lx_types.append('ID')
                lx_values.append(string)
                lx_lines.append(line)
        #integer number
        elif is_digit(c):
            num = ""
            #built number
            while i < len(code) and is_digit(code[i]):
                num += code[i]
                i += 1
            lx_types.append('INTEGER')
            lx_values.append(num)
            lx_lines.append(line)
        #reference: %
        elif c == '%':
            lx_types.append('REFERENCE')
            lx_values.append(c)
            lx_lines.append(line)
            i += 1
        #operators: addition or subtraction
        elif c in ADD_OPERATORS:
            lx_types.append('OPERATOR')
            lx_values.append(c)
            lx_lines.append(line)
            i += 1
        #operators: multiplication or division 
        elif c in MUL_OPERATORS:
            lx_types.append('OPERATOR')
            lx_values.append(c)
            lx_lines.append(line)
            i += 1
        #operators: relational
        elif c in ('<', '>', '='):
            # < , <= , <>
            if c == '<':
                #check next character
                # <= , <>
                if i + 1 < len(code) and code[i + 1] in ('=', '>'):
                    op = c + code[i + 1]
                    lx_types.append('OPERATOR')
                    lx_values.append(op)
                    lx_lines.append(line)
                    i += 2
                # <
                else:
                    lx_types.append('OPERATOR')
                    lx_values.append(c)
                    lx_lines.append(line)
                    i += 1
            # > , >=        
            elif c == '>':
                #check next character
                # >=
                if i + 1 < len(code) and code[i + 1] == '=':
                    op = c + code[i + 1]
                    lx_types.append('OPERATOR')
                    lx_values.append(op)
                    lx_lines.append(line)
                    i += 2
                # >
                else:
                    lx_types.append('OPERATOR')
                    lx_values.append(c)
                    lx_lines.append(line)
                    i += 1
            # =
            elif c == '=':
                lx_types.append('OPERATOR')
                lx_values.append(c)
                lx_lines.append(line)
                i += 1
        #assignment
        elif c == ':':
            if i + 1 < len(code) and code[i + 1] == '=':
                lx_types.append('ASSIGNMENT')
                lx_values.append(':=')
                lx_lines.append(line)
                i += 2
            else:
                lexer_error(f"Invalid token '{c}'.")
        #group symbols: parentheses, brackets
        elif c in GROUP_SYMBOLS:
            lx_types.append('SEPARATOR')
            lx_values.append(c)
            lx_lines.append(line)
            i += 1
        #delimiters: semicolon, comma
        elif c in DELIMETERS:
            lx_types.append('SEPARATOR')
            lx_values.append(c)
            lx_lines.append(line)
            i += 1
        #comments 
        elif c == '{':
            while i < len(code) and code[i] != '}':
                i += 1
            if i <len(code) and code[i] == '}':
                i += 1
        #unrecognized characters encountered
        else:
            lexer_error(f"Unrecognized character '{c}' found.")

    return lx_types, lx_values

###HELP FOR PARSER FUNCTIONS

#return current token as a triple: (type, value, line)
def current_token():
    global current_index, lx_types, lx_values, lx_lines
    if current_index < len(lx_types) and current_index < len(lx_values) and current_index < len(lx_lines):
        return (lx_types[current_index], lx_values[current_index], lx_lines[current_index])
    #current_index out of bounds
    return('EOF', '', 0)    #EOF token 

#print message and exit
def error(message):
    token = current_token()
    print(f"ERROR (line {token[2]}): {message}")
    print(f"Current token: {token}")
    sys.exit(1)

#check if current token matches the expected type and value
def match(expected_type, expected_value = None):
    global current_index
    token = current_token()
    #check current token's type
    #check current token's value if provided
    if token[0] == expected_type and (expected_value is None or token[1] == expected_value):
        current_index += 1
        return token
    #no match for current token's type and/or value
    else:
        error_msg = (f"Expected token type '{expected_type}' with value '{expected_value}', but found '{token}'.")
        error(error_msg)

###PARSER FUNCTIONS FOR EACH GRAMMAR RULE

#rule: program : 'πρόγραμμα' ID programblock
def program():
    match('KEYWORD', 'πρόγραμμα')
    match('ID')
    programblock()

#rule: programblock : declarations subprograms 
#                     'αρχή_προγράμματος' sequence 'τέλος_προγράμματος'
def programblock():
    addScope()              #add new scope for program block
    declarations()
    subprograms()
    match('KEYWORD', 'αρχή_προγράμματος')
    #generate quad 
    genQuad('begin_block', 'αρχή_προγράμματος', '_', '_')
    sequence()
    match('KEYWORD', 'τέλος_προγράμματος')
    #generate quad
    genQuad('halt', '_', '_', '_')
    #generate quad
    genQuad('end_block', 'τέλος_προγράμματος', '_', '_')
    generateSymbolTable()   #generate symbol table for program
    generateFinalCode()     #generate final code
    removeScope()           #remove program block scope

#rule: declarations : ( 'δήλωση' varlist )* 
def declarations():
    while current_token()[0] == 'KEYWORD' and current_token()[1] == 'δήλωση':
        match('KEYWORD', 'δήλωση')
        varlist()

#rule: varlist : ID ( ',' ID) *
def varlist():
    var_name_token = match('ID')
    var_name = var_name_token[1]        #get first variable name
    addEntity(Entity.variable(var_name, 'variable', getOffset())) #add first variable to symbol table
    while current_token()[0] == 'SEPARATOR' and current_token()[1] == ',':
        match('SEPARATOR', ',')
        var_name_token = match('ID')
        var_name = var_name_token[1]    #get additional variable names
        addEntity(Entity.variable(var_name, 'variable', getOffset())) #add variable to symbol table

#rule: subprograms : ( func | proc )*
def subprograms():
    while current_token()[0] == 'KEYWORD' and current_token()[1] in ('συνάρτηση', 'διαδικασία'):
        if current_token()[1] == 'συνάρτηση':
            func()
        else:
            proc()

#rule: func : 'συνάρτηση' ID '(' formalparlist ')' funcblock
def func():
    match('KEYWORD', 'συνάρτηση')
    func_name_token = match('ID')
    func_name = func_name_token[1]  #get function name
    addEntity(Entity.function(func_name, 'function'))
    addScope()                      #add new scope for function block       
    ############### extra 
    addEntity(Entity.variable(func_name, 'variable', getOffset()))  #add function to symbol table
    ###############
    match('SEPARATOR', '(')
    formalparlist()
    match('SEPARATOR', ')')
    #generate quad
    genQuad('begin_block', func_name, '_', '_')
    funcblock()
    generateSymbolTable()           #generate symbol table for function
    generateFinalCode()             #generate final code
    removeScope()                   #remove function block scope
    #generate quad
    genQuad('end_block', func_name, '_', '_')

#rule: proc : 'διαδικασία' ID '(' formalparlist ')' procblock
def proc():
    match('KEYWORD', 'διαδικασία')
    proc_name_token = match('ID')
    proc_name = proc_name_token[1]  #get procidure name
    addEntity(Entity.function(proc_name, 'procedure'))
    addScope()                      #add new scope for procedure block
    ############### extra
    addEntity(Entity.variable(proc_name, 'variable', getOffset()))  #add procedure to symbol table
    ###############
    match('SEPARATOR', '(')
    formalparlist()
    match('SEPARATOR', ')')
    #generate quad
    genQuad('begin_block', proc_name, '_', '_')
    procblock()
    generateSymbolTable()           #generate symbol table for procedure
    generateFinalCode()             #generate final code
    removeScope()                   #remove procedure block scope   
    #generate quad
    genQuad('end_block', proc_name, '_', '_')

#rule: formalparlist : varlist | (empty)
def formalparlist():
    if current_token()[0] == 'ID':
        varlist()

#rule: funcblock : 'διαπροσωπεία' funcinput funcoutput declarations 
#                    subprograms 
#                     'αρχή_συνάρτησης' sequence 'τέλος_συνάρτησης'
def funcblock():
    setStartingQuad()               #set starting quad for function
    match('KEYWORD', 'διαπροσωπεία')
    funcinput()
    funcoutput()
    declarations()
    subprograms()
    match('KEYWORD', 'αρχή_συνάρτησης')
    sequence()
    match('KEYWORD', 'τέλος_συνάρτησης')
    setFrameLength()                #set frame length for function

#rule: procblock : 'διαπροσωπεία' funcinput funcoutput declarations 
#                    subprograms 
#                     'αρχή_διαδικασίας' sequence 'τέλος_διαδικασίας'
def procblock():
    setStartingQuad()               #set starting quad for procedure
    match('KEYWORD', 'διαπροσωπεία')
    funcinput()
    funcoutput()
    declarations()
    subprograms()
    match('KEYWORD', 'αρχή_διαδικασίας')
    sequence()
    match('KEYWORD', 'τέλος_διαδικασίας')
    setFrameLength()                #set frame length for procedure

#rule: funcinput : 'είσοδος' varlist | (empty)
def funcinput():
    if current_token()[0] == 'KEYWORD' and current_token()[1] == 'είσοδος':
        match('KEYWORD', 'είσοδος')
        varlist()

#rule: funcoutput : 'έξοδος' varlist | (empty)
def funcoutput():
    if current_token()[0] == 'KEYWORD' and current_token()[1] == 'έξοδος':
        match('KEYWORD', 'έξοδος')
        varlist()

#rule: sequence : statement ( ';' statement )*
def sequence():
    statement()
    while current_token()[0] == 'SEPARATOR' and current_token()[1] == ';':
        match('SEPARATOR', ';')
        statement()

#rule: statement : assignment_stat 
#                       | if_stat 
#                       | while_stat   
#                       | do_stat 
#                       | for_stat  
#                       | input_stat   
#                       | print_stat 
#                       | call_stat
def statement():
    token = current_token()
    if token[0] == 'ID':
        assignment_stat()
    elif token[0] == 'KEYWORD':
        if token[1] == 'εάν':
            if_stat()
        elif token[1] == 'όσο':
            while_stat()
        elif token[1] == 'επανάλαβε':
            do_stat()
        elif token[1] == 'για':
            for_stat()
        elif token[1] == 'διάβασε':
            input_stat()
        elif token[1] == 'γράψε':
            print_stat()
        elif token[1] == 'εκτέλεσε':
            call_stat()
        else:
            error(f"Unexpected keyword in statement (line {token[2]}): {token[1]}")
    else:
        error(f"Unexpected token in statement (line {token[2]}): {token}")

#rule: assignment_stat : ID ':=' expression
def assignment_stat():
    var_token = match('ID')
    var_name = var_token[1]     #get variable name
    match('ASSIGNMENT', ':=')   #match assignment operator
    expr_place = expression()   #get result location
    #generate quad
    genQuad(':=', expr_place, '_', var_name)
    #generate final code
    loadvr(expr_place, "t0")
    storerv("t0", var_name)

#rule: if_stat : 'εάν' condition 'τότε' sequence elsepart 'εάν_τέλος'
def if_stat():
    match('KEYWORD', 'εάν')
    true_list, false_list = condition()     #evaluate condition
    match('KEYWORD', 'τότε')
    #backpatching -> all true condition jumps to 'then' block (sequence)
    backpatch(true_list, nextQuad())
    sequence()
    jump_to_end = makeList(nextQuad())      #jump to skip 'else' block
    #generate quad
    genQuad('jump', '_', '_', '_')
    #generate final code
    produce(f"j L{jump_to_end[0]}")
    #backpatching -> all false condition jumps to 'else' block (elsepart)
    backpatch(false_list, nextQuad())
    elsepart()
    #backpatching -> jump from end of 'then' block to here
    backpatch(jump_to_end, nextQuad())
    match('KEYWORD', 'εάν_τέλος')

#rule: elsepart : 'αλλιώς' sequence | (empty)
def elsepart():
    if current_token()[0] == 'KEYWORD' and current_token()[1] == 'αλλιώς':
        match('KEYWORD', 'αλλιώς')
        sequence()

#rule: while_stat : 'όσο' condition 'επανάλαβε' sequence 'όσο_τέλος'
def while_stat():
    match('KEYWORD', 'όσο')
    loop_start = nextQuad()                 #save starting position to return for loop
    true_list, false_list = condition()     #evaluate loop condition
    match('KEYWORD', 'επανάλαβε')
    #backpatching -> all true condition jumps to the start of the loop body (sequence)
    backpatch(true_list, nextQuad())
    sequence()
    #generate quad
    genQuad('jump', '_', '_', loop_start)
    #generate final code
    produce(f"j L{loop_start}")
    #backpatching -> all false condition jumps to exit after the loop
    backpatch(false_list, nextQuad())
    match('KEYWORD', 'όσο_τέλος')

#rule: do_stat : 'επανάλαβε' sequence 'μέχρι' condition
def do_stat():
    match('KEYWORD', 'επανάλαβε')
    loop_start = nextQuad()                 #save starting position to return for loop
    sequence()
    match('KEYWORD', 'μέχρι')
    true_list, false_list = condition()     #evaluate exit condition
    #backpatching -> all false condition jumps to the start of the loop body (sequence)
    backpatch(false_list, loop_start)
    #generate final code
    produce(f"j L{loop_start}")
    #backpatching -> all true condition jumps to exit after the loop
    backpatch(true_list, nextQuad())    

#rule: for_stat : 'για' ID ':=' expression 'έως' expression step 
#                   'επανάλαβε' sequence 'για_τέλος'
def for_stat():
    match('KEYWORD', 'για')
    id_token = match('ID')
    var_name = id_token[1]                      #get variable name
    match('ASSIGNMENT', ':=')
    start_value = expression()                  #evaluate starting value expression
    #generate quad
    genQuad(':=', start_value, '_', var_name)   #initialize loop variable
    match('KEYWORD', 'έως')
    end_value = expression()                    #evaluate final value expression
    step_value = step()                         #use step() for step value or default
    loop_check = nextQuad()                     #save position for loop condition
    temp_cond = newTemp()                       #temporary variable storing condition
    #generate quad
    genQuad('<=', var_name, end_value, temp_cond)   #generate loop condition (var <= end_value)
    cond_true = makeList(nextQuad())            #label for true condition
    #generate quad
    genQuad('jump', temp_cond, '_', '_')        #jump for true condition
    match('KEYWORD', 'επανάλαβε')
    body_start = nextQuad()                     #save start position for loop body (sequence)
    sequence()
    #increment loop variable
    temp_sum = newTemp()                        #temporary variable storing loop variable
    #generate quad
    genQuad('+', var_name, step_value, temp_sum)    #temp = var + step
    #generate quad
    genQuad(':=', temp_sum, '_', var_name)          #var = temp
    #generate quad
    genQuad('jump', '_', '_', loop_check)           #jump back to condition check
    #generate final code
    produce(f"j L{loop_check}")
    #backpatching -> all true condition jumps to the start of loop body
    backpatch(cond_true, body_start)
    match('KEYWORD', 'για_τέλος')

#rule: step : 'με_βήμα' expression | (empty)
def step():
    if current_token()[0] == 'KEYWORD' and current_token()[1] == 'με_βήμα':
        match('KEYWORD', 'με_βήμα')
        return expression()     #return evaluated step expression
    return '1'                  #default step is 1

#rule: print_stat : 'γράψε' expression
def print_stat():
    match('KEYWORD', 'γράψε')
    expr_result = expression()              #evaluate the expression to print
    #generate quad
    genQuad('out', expr_result, '_', '_')   #output quad to print result
    #generate final code
    loadvr(expr_result, "a0")               #load result to a0 register    
    produce("li a7, 1")                     #load syscall for print
    produce("ecall")                        #call syscall to print

#rule: input_stat : 'διάβασε' ID
def input_stat():
    match('KEYWORD', 'διάβασε')
    id_token = match('ID')                  #get identifier
    var_name = id_token[1]                  #get variable name
    #generate quad
    genQuad('in', var_name, '_', '_')       #input quad to read variable
    #generate final code
    produce("li a7, 5")                     #load syscall for read
    produce("ecall")                        #call syscall to read

#rule: call_stat : 'εκτέλεσε' ID idtail
def call_stat():
    match('KEYWORD', 'εκτέλεσε')
    id_token = match('ID')      #get identifier
    id_name = id_token[1]       #get identifier name
    if idtail():                #if idtail contains actualpars
        #generate quad
        genQuad('call', id_name, '_', '_')

#rule: idtail : actualpars | (empty)
def idtail():
    if current_token()[0] == 'SEPARATOR' and current_token()[1] == '(':
        actualpars()
        return True     #indicate call quad generation
    return False        #no parameters provided

#rule: actualpars : '(' actualparlist ')'
def actualpars():
    match('SEPARATOR', '(')
    actualparlist()
    match('SEPARATOR', ')')

#rule: actualparlist : actualparitem ( ',' actualparitem )* | (empty)
def actualparlist():
    if current_token()[0] in ('INTEGER', 'ID', 'KEYWORD', 'OPERATOR'):
        actualparitem()
        while current_token()[0] == 'SEPARATOR' and current_token()[1] == ',':
            match('SEPARATOR', ',')
            actualparitem()

#rule: actualparitem : expression | '%' ID
def actualparitem():
    if current_token()[0] == 'REFERENCE' and current_token()[1] == '%':
        match('REFERENCE', '%')
        ref_var_token = match('ID')
        ref_var = ref_var_token[1]                  #variable passed by reference
        #generate quad
        genQuad('par', ref_var, 'REF', '_')         #REF parameter quad
        addEntity(Entity.parameter(ref_var, 'parameter', getOffset(), 'REF'))  #add reference parameter to symbol table
    else:
        expr_result = expression()                  #evaluate expression result
        #generate quad
        genQuad('par', expr_result, 'CV', '_')      #CopyValue parameter quad
        addEntity(Entity.parameter(expr_result, 'parameter', getOffset(), 'CV'))  #add copy value parameter to symbol table

#rule: condition : boolterm ( 'ή' boolterm )*
def condition():
    true_list, false_list = boolterm()                  #evaluate first boolean term
    while current_token()[0] == 'KEYWORD' and current_token()[1] == 'ή':
        match('KEYWORD', 'ή')
        #backpatching -> previous term false exit to next term
        backpatch(false_list, nextQuad())
        next_true, false_list = boolterm()              #evaluate next boolean term
        true_list = mergeList(true_list, next_true)     #merge true lists
    return true_list, false_list                        #return final true and false jump lists

#rule: boolterm : boolfactor ( 'και' boolfactor )*
def boolterm():
    true_list, false_list = boolfactor()                #evaluate first boolean factor
    while current_token()[0] == 'KEYWORD' and current_token()[1] == 'και':
        match('KEYWORD', 'και')
        #backpatching -> previous factor true exit to next factor
        backpatch(true_list, nextQuad())
        true_list, next_false = boolfactor()            #evaluate next boolean factor
        false_list = mergeList(false_list, next_false)  #merge false lists
    return true_list, false_list                        #return final true and false jump lists

#rule: boolfactor : 'όχι' '[' condition ']' 
#                   | '[' condition ']'     
#                   | expression relational_oper expression
def boolfactor():
    if current_token()[0] == 'KEYWORD' and current_token()[1] == 'όχι':
        match('KEYWORD', 'όχι')
        match('SEPARATOR', '[')
        true_list, false_list = condition() #evaluate condition
        match('SEPARATOR', ']')
        return false_list, true_list        #return reverse lists due to NOT
    elif current_token()[0] == 'SEPARATOR' and current_token()[1] == '[':
        match('SEPARATOR', '[')
        true_list, false_list = condition() #evaluate condition
        match('SEPARATOR', ']')
        return true_list, false_list        #return lists as is
    else:
        left = expression()                 #get left side
        op = relational_oper()              #get operator
        right = expression()                #get right side
        true_quad = nextQuad()              #label for conditional jump(true branch)
        #generate quad
        genQuad(op, left, right, '_')
        false_quad = nextQuad()             #label for unconditional jump(false branch)
        #generate quad
        genQuad('jump', '_', '_', '_')
        return makeList(true_quad), makeList(false_quad)    #return lists of quads needing patching

#rule: expression : optional_sign term ( add_oper term )*
def expression():
    sing = optional_sign()  #get oprtional sign
    place = term()          #get first term

    if sing == '-':
        temp = newTemp()    #temporary variable storing result
        #generate quad
        genQuad('-', '0', place, temp)
        place = temp        #update place to point to new temporary result

    while current_token()[0] == 'OPERATOR' and current_token()[1] in ('+', '-'):
        op_token = match('OPERATOR')   
        op = op_token[1]            #get operator
        right = term()              #next term
        temp = newTemp()            #temporary variable storing result
        #generate quad
        genQuad(op, place, right, temp)
        place = temp                #update place to point to new temporary result
    return place                    #return final result

#rule: term : factor ( mul_oper factor )*
def term():
    place = factor()                #get first factor
    while current_token()[0] == 'OPERATOR' and current_token()[1] in ('*', '/'):
        op_token = match('OPERATOR')
        op = op_token[1]            #get operator
        right = factor()            #next term
        temp = newTemp()            #temporary variable storing result
        #generate quad
        genQuad(op, place, right, temp)
        place = temp                #update place to point to new temporary result
    return place                    #return final result

#rule: factor : INTEGER 
#               | '(' expression ')' 
#               | ID idtail
def factor():
    token = current_token()
    if token[0] == 'INTEGER':
        match('INTEGER')
        return token[1]                 #return integer value as string
    elif token[0] == 'SEPARATOR' and token[1] == '(':
        match('SEPARATOR', '(')
        expr_place = expression()       #get expression inside parentheses
        match('SEPARATOR', ')')
        return expr_place               #return the result of the inner expression
    elif token[0] == 'ID':
        id_name_token = match('ID')
        id_name = id_name_token[1]      #get identifier name
        idtail()                    
        return id_name                  #return identifier (variable name or function result)
    else:
        error(f"Unexpected token in factor (line {token[2]}): {token}")

#rule: relational_oper : '=' | '<=' | '>=' | '<>' | '<' | '>'
def relational_oper():
    token = current_token()
    if token[0] == 'OPERATOR' and token[1] in ('=', '<=', '>=', '<>', '<', '>'):
        matched = match('OPERATOR')
        return matched[1]       #return relational operator
    else:
        error(f"Expected relational operator (line {token[2]}), found: {token}")

#rule: optional_sign : add_oper | (empty)
def optional_sign():
    if current_token()[0] == 'OPERATOR' and current_token()[1] in ('+', '-'):
        matched = match('OPERATOR')
        return matched[1]       #return sign
    return None                 #no sign found

###QUAD

#the Quad class represents a quadruple (quad) of intermediate code 
class Quad:
    def __init__(self, label, op, t1place, t2place, w):
        self.label = label      #quad number (1, 2, 3, ...)
        self.op = op            #operator (+, :=, jump, ...)
        self.t1place = t1place  #first operant
        self.t2place = t2place  #second operant
        self.w = w              #result or jump target

    #prints the quad as a string
    def __str__(self):
        return f"{self.label}: {self.op}, {self.t1place}, {self.t2place}, {self.w}"

#generates a new Quad and appends it to the global 'quads' list
def genQuad(op, t1place, t2place, w):
    global label
    quads.append(Quad(label, op, t1place, t2place, w))
    label += 1

#returns the next available quad label
def nextQuad():
    global label
    return label
    
#creates and returns a new temporary variable name (T_0, T_1, ...)
def newTemp():
    global tempCounter
    temp = "T_" + str(tempCounter)
    temp_entity = Entity.variable(temp, 'tempVariable', getOffset())
    addEntity(temp_entity)
    tempCounter += 1
    return temp

#returns a list containing a single element x
def makeList(x):
    return [x]
    
#merges two lists into one
def mergeList(list1, list2):
    return list1 + list2
    
#backpatches-updates all quads in the list, replacing "_" with the provided label
def backpatch(list, label):
    global quads

    for quadLabel in list:
        found = False
        for quad in quads:
            if quadLabel == quad.label and quad.w == "_":
                quad.w = label
                found = True
        if not found:
            error(f"Quad with label {quadLabel} not found for backpatching.")

#generates intermediate code and writes it to a file
def generateIntermediateCode():
    global quads
    global intermediate_code_file

    for quad in quads:
        intermediate_code_file.write(f"{quad.label}: {quad.op}, {quad.t1place}, {quad.t2place}, {quad.w}\n")

###ΕΝΤΙΤΥ

#represents entities in symbol table
class Entity:
    def __init__(self, name, entity_type):
        self.name = name                #entity name
        self.entity_type = entity_type  #type (variable, function, procedure, parameter, tempVariable)
    
    #for variables and temporary variables
    @classmethod
    def variable(cls, name, entity_type, offset):
        object = cls(name, entity_type)  
        object.offset = offset           
        return object                   
    
    #for functions and procedures
    @classmethod
    def function(cls, name, entity_type):
        object = cls(name, entity_type)
        object.startingQuad = None      #set starting quad for function
        object.frameLength = None       #set frame length for function
        return object               
    
    #for parameters
    @classmethod 
    def parameter(cls, name, entity_type, offset, mode):
        object = cls(name, entity_type)  
        object.offset = offset          
        object.mode = mode               #set mode (REF or CV)
        return object

    #prints the entity as a string
    def __repr__(self):
        repr_str = f"Entity name = {self.name}, type = {self.entity_type}"
        if self.entity_type in ('variable', 'tempVariable'):
            repr_str += f", offset = {self.offset}"
        if self.entity_type in ('function', 'procedure'):
            repr_str += f", startingQuad = {self.startingQuad}, frameLength = {self.frameLength}"
        if self.entity_type == 'parameter':
            repr_str += f", offset = {self.offset}, mode = {self.mode}"
        return repr_str

#sets starting quad
def setStartingQuad():
    global scopes

    if len(scopes) > 1:
        #set starting quad for the function or procedure in the previous scope
        scopes[-2].entities[-1].startingQuad = nextQuad()

#sets frame length
def setFrameLength():
    global scopes

    if len(scopes) > 1:
        #set frame length for the function or procedure in the previous scope
        scopes[-2].entities[-1].frameLength = getOffset()

###SCOPE

#represents level in symbol table
class Scope:
    def __init__(self, nestingLevel):
        self.nestingLevel = nestingLevel    #nesting level of the scope
        self.entities = []                  #list of entities in this scope

    #prints scope's properties as a string
    def __repr__(self):
        return f"<Scope nestingLevel = {self.nestingLevel}, offset = {self.offset}, entities = {self.entities}>"

#adds new scope to the stack and sets it as current
def addScope():
    global scopes
    scopes.append(Scope(len(scopes))) 

#deletes current scope and restores the previous one
def removeScope():
    global scopes
    if len(scopes) > 0:
        del scopes[-1]

#adds entity to the current scope
def addEntity(entity):
    global scopes
    if scopes:
        scopes[-1].entities.append(entity) 

#returns the offset for the current scope
def getOffset():
    global scopes
    offset = 12
    if scopes:
        for entity in scopes[-1].entities:
            #skip function and procedure entities
            if entity.entity_type == 'function' or entity.entity_type == 'procedure':
                continue
            offset += 4
    return offset

#generate symbol table and write it to a file
def generateSymbolTable():
    global scopes
    global symbol_table_file
    symbol_table = ""
    for scope in scopes:
        symbol_table += f"Scope {scopes.index(scope)}:"
        for entity in scope.entities:
            if entity.entity_type in ('variable', 'tempVariable'):
                symbol_table += f"  |{entity.name}/{entity.offset}|"
            elif entity.entity_type in ('function', 'procedure'):
                symbol_table += f"  |{entity.name}/{entity.startingQuad}/{entity.frameLength}|"
            elif entity.entity_type == 'parameter':
                symbol_table += f"  |{entity.name}/{entity.offset}/{entity.mode}|"
        symbol_table += "\n"
    if len(scopes) > 1:
        symbol_table += f"End of function {scopes[-2].entities[-1].name}.\n"
    if len(scopes) == 1:
        symbol_table += f"End of program.\n"
    symbol_table += "---------------------------------------\n"
    symbol_table_file.write(symbol_table)

###HELP FUNCTIONS FOR FINAL CODE 

#gets offset of variable from symbol table 
def findOffset(variable):
    global scopes
    if scopes:
        for i in range(len(scopes) - 1, -1, -1):
            for entity in scopes[i].entities:
                if entity.name == variable and entity.entity_type in {'variable', 'tempVariable', 'parameter'}:
                    return entity.offset
    error(f"Offset for variable '{variable}' not found.")

#calculates frame length of main function 
def findMainFrameLength():
    global scopes
    if len(scopes) == 1:
        return getOffset()
    
#checks if variable is local (in current scope)    
def isLocalVariable(variable):
    global scopes
    if scopes:
        current_scope = scopes[-1]
        for entity in current_scope.entities:
            if entity.name == variable and entity.entity_type in {'variable', 'tempVariable', 'parameter'}:
                return True #variable found in current scope
    return False            #variable not found in current scope      

#checks if variable is declared in ancestor scope
def isAncestorVariable(variable):
    global scopes
    if len(scopes) > 1:
        for i in range(len(scopes) - 1,):
            for entity in scopes[i].entities:
                if entity.name == variable and entity.entity_type in {'variable', 'parameter'}:
                    return True #variable found in ancestor scope
    return False                #variable not found in ancestor scope

#checks if variable is global (declared in the first scope)
def isGlobalVariable(variable):
    global scopes
    if scopes:
        global_scope = scopes[0]
        for entity in global_scope.entities:
            if entity.name == variable and entity.entity_type == 'variable':
                return True #variable found in global scope                                        
    return False            #variable not found in global scope

#checks if variable is parameter passed by reference in current scope
def isParameterPassedByReference(variable):
    global scopes
    if scopes:
        current_scope = scopes[-1]
        for entity in current_scope.entities:
            if entity.name == variable and entity.entity_type == 'parameter' and entity.mode == 'REF':
                return True #parameter found in current scope
    return False            #parameter not found in current scope

#checks if caller is parent function/procedure of callee
def isParentCaller(calee):
    global scopes
    if len(scopes) > 1:
        parent_scope = scopes[-2]
        for entity in parent_scope.entities:
            if entity.name == calee and entity.entity_type in {'function', 'procedure'}:
                return True #caller is parent of callee
    return False            #caller is not parent of callee

#returns frame length of function/procedure from symbol table
def getFrameLength(function_name):
    global scopes
    for scope in scopes:
        for entity in scope.entities:
            if entity.name == function_name and entity.entity_type in {'function', 'procedure'}:
                return entity.frameLength   #frame length of function/procedure
    return 0                                #function/procedure not found in symbol table

#write assembly-like code to the output file
def produce(command):
    global final_code_file   #file to write final code
    if command.strip().endswith(":"):
        final_code_file.write("\n" + command.strip() + "\n")
    else:
        final_code_file.write("    " + command.strip() + "\n")

#generate final code to access a variable stored in the activation record of an ancestor function or procedure
def gnlvcode(variable):
    global quads
    global scopes

    #calculate nesting level difference
    def findLevels(variable):
        level = 0
        for scope in reversed(scopes):
            for entity in scope.entities:
                if entity.name == variable:
                    return level
            level+=1
    #step 1: move to the parent of the current function/procedure
    #the access link of the parent is stored at -4(sp)
    produce("lw t0, -4(sp)")
    repeat = findLevels(variable)
    #step 2: move up n-1 levels using the access links
    for i in range(repeat):
        #for each additional level, it uses -4(t0) to traverse further up
        produce("lw t0, -4(t0)")
    #step 3: add the offset to point to the variable's memory location
    #the result is stored in t0 (either the value or the address of the variable)
    produce(f"addi t0, t0, -{str(findOffset(variable))}")

#generate final code to load a variable from memory into a register
def loadvr(variable, register):
    global scopes
    #case 6: integer constant
    if variable.isdigit():
        #load the constant directly into the register
        produce(f"li {register}, {variable}")
        return 
    #search for the variable in the symbol table (scopes)
    for i in range(len(scopes) - 1, -1, -1):        #start from current scope and move upwards
        for entity in scopes[i].entities:
            if entity.name == variable and entity.entity_type in {'variable', 'tempVariable', 'parameter'}:
                #case 5: global variable (belongs in the first scope)
                if i == 0 and entity.entity_type == 'variable': 
                    #value is loaded directly using its offset to the global pointer
                    produce(f"lw {register}, -{findOffset(variable)}(gp)")  
                #case 1: local variable, parameter or temporary variable passed by value  
                #in current scope
                elif i == len(scopes) - 1 and (entity.entity_type in {'variable', 'tempVariable'} or (entity.entity_type == 'parameter' and entity.mode == 'CV')):           
                    #value is loaded directly using its offset to the stack pointer
                    produce(f"lw {register}, -{findOffset(variable)}(sp)")
                #case 2: parameter passed by reference 
                #in current scope
                elif i == len(scopes) - 1 and entity.entity_type == 'parameter' and entity.mode == 'REF':
                    #load address of the variable in t0
                    produce(f"lw t0, -{findOffset(variable)}(sp)") 
                    #value is loaded from the address in t0
                    produce(f"lw {register}, (t0)")   
                #case 3: local variable, parameter passed by value 
                #in ancestor scope
                elif i < len(scopes) - 1 and (entity.entity_type in {'variable', 'tempVariable'} or (entity.entity_type == 'parameter' and entity.mode == 'CV')):
                    #use gnlvcode to get the address of the variable and store it in t0
                    gnlvcode(variable) 
                    #value is loaded from the address in t0 
                    produce(f"lw {register}, (t0)")
                #case 4: parameter passed by reference
                #in ancestor scope 
                elif i < len(scopes) - 1 and entity.entity_type == 'parameter' and entity.mode == 'REF':
                    #use gnlvcode to get the address of the variable and store it in t0
                    gnlvcode(variable) 
                    #load address of the variable in t0
                    produce(f"lw t0, (t0)") 
                    #value is loaded from the address in t0
                    produce(f"lw {register}, (t0)")
                return
    error(f"Variable '{variable}' not found in any scope.")

#generate final code to store the value of a register into a variable in memory
def storerv(register, variable):
    global scopes
    #case 6: integer constant
    if variable.isdigit():
        #load constant into t0
        produce(f"li t0, {variable}")
        #store t0 
        produce(f"sw t0, {register}")
        return 
    #search for the variable in the symbol table (scopes)
    for i in range(len(scopes) - 1, -1, -1):        #start from current scope and move upwards
        for entity in scopes[i].entities:
            if entity.name == variable and entity.entity_type in {'variable', 'tempVariable', 'parameter'}:
                #case 5: global variable (belongs in the first scope)
                if i == 0 and entity.entity_type == 'variable': 
                    #value is stored directly using its offset to the global pointer
                    produce(f"sw {register}, -{findOffset(variable)}(gp)")
                #case 1: local variable, parameter passed by value or temporary variable
                #in current scope
                elif i == len(scopes) - 1 and (entity.entity_type in {'variable', 'tempVariable'} or (entity.entity_type == 'parameter' and entity.mode == 'CV')):            
                    #value is stored directly using its offset to the stack pointer
                    produce(f"sw {register}, -{findOffset(variable)}(sp)")
                #case 2: parameter passed by reference 
                #in current scope
                elif i == len(scopes) - 1 and entity.entity_type == 'parameter' and entity.mode == 'REF':
                    #load address of the variable in t0
                    produce(f"lw t0, -{findOffset(variable)}(sp)") 
                    #value is stored from the address in t0
                    produce(f"sw {register}, (t0)")   
                #case 3: local variable, parameter passed by value 
                #in ancestor scope
                elif i < len(scopes) - 1 and (entity.entity_type in {'variable', 'tempVariable'} or (entity.entity_type == 'parameter' and entity.mode == 'CV')):
                    #use gnlvcode to get the address of the variable and store it in t0
                    gnlvcode(variable) 
                    #value is stored from the address in t0 
                    produce(f"sw {register}, (t0)")
                #case 4: parameter passed by reference
                #in ancestor scope 
                elif i < len(scopes) - 1 and entity.entity_type == 'parameter' and entity.mode == 'REF':
                    #use gnlvcode to get the address of the variable and store it in t0
                    gnlvcode(variable) 
                    #load address of the variable in t0
                    produce(f"lw t0, (t0)") 
                    #value is stored from the address in t0
                    produce(f"sw {register}, (t0)")
                return
    error(f"Variable '{variable}' not found in any scope.")

#generates final code and writes it to a file
def generateFinalCode():
    global quads
    global final_code_file
    parameterCounter = -1

    for quad in quads:
        label, op, x, y, z = quad.label, quad.op, quad.t1place, quad.t2place, quad.w

        if op == "begin_block":
            produce(f"L{x}:\n")
        else:
            produce(f"L{label}:\n")

        if op == ":=":                                  #assignment
            loadvr(x, "t0") 
            storerv("t0", z)
        elif op in {"+", "-", "*", "/"}:                #arithmetic operations
            loadvr(x, "t1")
            loadvr(y, "t2")
            if op == "+":
                produce(f"add t1, t2, t1")
            elif op == "-":
                produce(f"sub t1, t2, t1")
            elif op == "*":
                produce(f"mul t1, t2, t1")
            elif op == "/":
                produce(f"div t1, t2, t1")
            storerv("t1", z)
        elif op == "jump":                              #unconditional jump 
            produce(f"j L{str(z)}")
        elif op in {"<", "<=", ">", ">=", "==", "!="}:  #conditional jump
            loadvr(x, "t1")
            loadvr(y, "t2")
            if op == "<":
                produce(f"blt t1, t2, L{str(z)}")
            elif op == "<=":
                produce(f"ble t1, t2, L{str(z)}")
            elif op == ">":
                produce(f"bgt t1, t2, L{str(z)}")
            elif op == ">=":
                produce(f"bge t1, t2, L{str(z)}")
            elif op == "==":
                produce(f"beq t1, t2, L{str(z)}")
            elif op == "!=":
                produce(f"bne t1, t2, L{str(z)}")
        elif op == "halt":                              #program termination
            produce("li a0, 0")                             #load 0 into a0
            produce("li a7, 93")                            #system call for exit                                     
            produce("ecall")                                #exit program                            
        elif op == "begin_block":                       #beginning of a block
            if x == "αρχή_προγράμματος":
                produce("L0:")                              #define label for main (L0)
                produce("j main")                           #jump to main        
                produce("main:")                            #define label for main        
                produce(f"addi sp, sp, {str(findMainFrameLength())}")   #adjust stack pointer for main
                produce("mv gp, sp")                        #set global pointer to stack pointer                    
            else:
                pass
        elif op == "end_block":                         #end of a block
            if x == "τέλος_προγράμματος":
                produce("li a0, 0")                         #load 0 into a0  
                produce("li a7, 93")                        #system call for exit                                     
                produce("ecall")                            #exit program
            else:
                produce(f"lw ra, (sp)")                     #load return address from stack
                produce(f"jr ra")                           #jump to return address                       
        elif op == "out":                               #output  
            loadvr(x, "a0")                                 #load value to print (of x to a0)
            produce("li a7, 1")                             #system call for print 
            produce("ecall")                                #print value
        elif op == "in":                                #input
            produce("li a7, 5")                             #system call for input
            produce("ecall")                                #read value
            storerv("a0", x)                                #store input value in x
        elif op == "par":
            parameterCounter += 1
            if y == "CV":
                loadvr(x, "t0")
                produce(f"sw t0, {str(-12+4*parameterCounter)}(fp)")
            elif y == "REF":
                if isLocalVariable(x):
                    produce(f"addi t0, sp, -{findOffset(x)}")
                elif isAncestorVariable(x):
                    gnlvcode(x)
                elif isGlobalVariable(x):
                    produce(f"addi t0, gp, -{findOffset(x)}")
                elif isParameterPassedByReference(x):
                    produce(f"lw t0, -{findOffset(x)}(sp)")
                elif isParameterPassedByReference(x) and isAncestorVariable(x):
                    gnlvcode(x)
                    produce(f"lw t0, (t0)")
                produce(f"sw t0, {str(-12+4*parameterCounter)}(fp)")
        elif op == "par" and x == "ret":                #return value address
            produce(f"add t0, sp, -{findOffset(x)}")       #calculate address of return value
            produce(f"sw t0, -8(fp)")                       #store address in return slot
        elif op == "ret":                               #return value     
            produce(f"lw t0, -8(fp)")                       #load return address
            produce(f"lw t1, -{findOffset(x)}(sp)")         #load return value (x)
            produce(f"sw t1, (t0)")                         #store return value at return address 
        elif op == "call":                              #function/procedure call  
            if isParentCaller(x):
                produce(f"sw sp, -4(fp)")                   #store stack pointer in access link
            else:
                produce(f"lw t0, -4(sp)")                   #load access link of parent function
                produce(f"sw t0, -4(fp)")                   #store access link in current function
            frameLength = getFrameLength(x)                 #get frame length of calee function/procedure
            produce(f"add sp, sp, {frameLength}")          #adjust stack pointer for calee function/procedure
            produce(f"sw ra, (sp)")                         #store return address in stack
            produce(f"jal {x}")                             #jump to calee function/procedure
            produce(f"add sp, sp, -{frameLength}")         #restore stack pointer after call


#####MAIN PROGRAM
lexer()  

#print(len(lx_types))
#print(len(lx_values))
#print(len(lx_lines))
#print(line) 
#for i in range(len(lx_types)):
#    print(f"{lx_lines[i]}: {lx_types[i]} - {lx_values[i]}")
#print("++++++++++++++++++\n")

program()
#check if there are extra tokens after parsing
#if current_token()[0] != 'EOF':
#    error(f"Extra tokens found after end of program (line {current_token()[2]}).")
#print("The syntax is correct.")

generateIntermediateCode()