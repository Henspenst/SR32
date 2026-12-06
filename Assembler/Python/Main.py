import argparse
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class sourceLocation:
    filename: str
    line: int
    column: int


@dataclass
class token:
    type: str
    text: str
    location: sourceLocation


@dataclass
class statement:
    kind: str
    name: str | None
    operands: list
    location: sourceLocation
    length: int = 0


@dataclass
class function:
    name: str
    statements: list
    location: sourceLocation


@dataclass
class snippet:
    name: str
    type: str
    statements: list
    filename: str


@dataclass
class sourceFile:
    filename: str
    statements: list
    usages: set
    imports: dict
    identifier: str


aliases = {
    # ALU
    "add": {
        "output": [["alu", "f0", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "sub": {
        "output": [["alu", "f1", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "and": {
        "output": [["alu", "f2", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "or": {
        "output": [["alu", "f3", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "xor": {
        "output": [["alu", "f4", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "sll": {
        "output": [["alu", "f5", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "slr": {
        "output": [["alu", "f6", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "sar": {
        "output": [["alu", "f7", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    # ALUI
    "addi": {
        "output": [["alui", "f0", "$rd", "$rs", "$imm"]],
        "input": ["rd", "rs", "imm"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "subi": {
        "output": [["alui", "f1", "$rd", "$rs", "$imm"]],
        "input": ["rd", "rs", "imm"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "andi": {
        "output": [["alui", "f2", "$rd", "$rs", "$imm"]],
        "input": ["rd", "rs", "imm"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "ori": {
        "output": [["alui", "f3", "$rd", "$rs", "$imm"]],
        "input": ["rd", "rs", "imm"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "xori": {
        "output": [["alui", "f4", "$rd", "$rs", "$imm"]],
        "input": ["rd", "rs", "imm"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "slli": {
        "output": [["alui", "f5", "$rd", "$rs", "$imm"]],
        "input": ["rd", "rs", "imm"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "slri": {
        "output": [["alui", "f6", "$rd", "$rs", "$imm"]],
        "input": ["rd", "rs", "imm"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "sari": {
        "output": [["alui", "f7", "$rd", "$rs", "$imm"]],
        "input": ["rd", "rs", "imm"],
        "inputTypes": ["register", "register", "imm13"],
    },
    # Move
    "mov": {
        "output": [["alu", "f0", "$rd", "$rs", "r0"]],
        "input": ["rd", "rs"],
        "inputTypes": ["register", "register"],
    },
    # Load
    "load": {
        "output": [["ldr", "f0", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "loadhalf": {
        "output": [["ldr", "f1", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "loadbyte": {
        "output": [["ldr", "f2", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "loadupper": {
        "output": [["ldr", "f3", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "loadshalf": {
        "output": [["ldr", "f4", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "loadsbyte": {
        "output": [["ldr", "f5", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
    },
    # Store
    "store": {
        "output": [["str", "f0", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "storehalf": {
        "output": [["str", "f1", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
    },
    "storebyte": {
        "output": [["str", "f2", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
    },
    # Immediate load
    "loadimm": {
        "output": [["ldi", "f0", "$rd", "$imm"]],
        "input": ["rd", "imm"],
        "inputTypes": ["register", "imm16"],
    },
    "loadimmupper": {
        "output": [["ldi", "f1", "$rd", "$imm"]],
        "input": ["rd", "imm"],
        "inputTypes": ["register", "imm16"],
    },
    "loadimmsigned": {
        "output": [["ldi", "f2", "$rd", "$imm"]],
        "input": ["rd", "imm"],
        "inputTypes": ["register", "simm16"],
    },
    "loadimmupperkeep": {
        "output": [["ldi", "f3", "$rd", "$imm"]],
        "input": ["rd", "imm"],
        "inputTypes": ["register", "imm16"],
    },
    "loadimmlowerkeep": {
        "output": [["ldi", "f4", "$rd", "$imm"]],
        "input": ["rd", "imm"],
        "inputTypes": ["register", "imm16"],
    },
    "loadword": {
        "output": [["ldi", "f1", "$rd", "$immh"], ["ldi", "f4", "$rd", "$imml"]],
        "input": ["rd", "immh", "imml"],
        "inputTypes": ["register", "imm16", "imm16"],
    },
    # Comparisons
    "seq": {
        "output": [["set", "f0", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "sne": {
        "output": [["set", "f1", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "slt": {
        "output": [["set", "f2", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "sge": {
        "output": [["set", "f3", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "sltu": {
        "output": [["set", "f4", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    "sgeu": {
        "output": [["set", "f5", "$rd", "$rs1", "$rs2"]],
        "input": ["rd", "rs1", "rs2"],
        "inputTypes": ["register", "register", "register"],
    },
    # Branches
    "beq": {
        "output": [["bra", "f0", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
        "relative": True,
    },
    "bneq": {
        "output": [["bra", "f1", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
        "relative": True,
    },
    "blt": {
        "output": [["bra", "f2", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
        "relative": True,
    },
    "bge": {
        "output": [["bra", "f3", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
        "relative": True,
    },
    "bltu": {
        "output": [["bra", "f4", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
        "relative": True,
    },
    "bgeu": {
        "output": [["bra", "f5", "$rd", "$rs", "$offset"]],
        "input": ["rd", "rs", "offset"],
        "inputTypes": ["register", "register", "imm13"],
        "relative": True,
    },
}

registerAliases = {
    # Special
    "zero": 0,
    "ra": 1,
    "sp": 2,
    "gp": 3,
    "fp": 4,
    # Arguments / return values
    "a0": 5,
    "a1": 6,
    "a2": 7,
    "a3": 8,
    "a4": 9,
    "a5": 10,
    "a6": 11,
    "a7": 12,
    # Temporaries
    "t0": 13,
    "t1": 14,
    "t2": 15,
    "t3": 16,
    "t4": 17,
    "t5": 18,
    "t6": 19,
    "t7": 20,
    "t8": 21,
    # Saved registers
    "s0": 22,
    "s1": 23,
    "s2": 24,
    "s3": 25,
    "s4": 26,
    "s5": 27,
    "s6": 28,
    "s7": 29,
    "s8": 30,
    # Program counter
    "pc": 31,
    "r0": 0,
    "r1": 1,
    "r2": 2,
    "r3": 3,
    "r4": 4,
    "r5": 5,
    "r6": 6,
    "r7": 7,
    "r8": 8,
    "r9": 9,
    "r10": 10,
    "r11": 11,
    "r12": 12,
    "r13": 13,
    "r14": 14,
    "r15": 15,
    "r16": 16,
    "r17": 17,
    "r18": 18,
    "r19": 19,
    "r20": 20,
    "r21": 21,
    "r22": 22,
    "r23": 23,
    "r24": 24,
    "r25": 25,
    "r26": 26,
    "r27": 27,
    "r28": 28,
    "r29": 29,
    "r30": 30,
    "r31": 31,
}

instructions = {
    "nop": {"opcode": 0, "args": []},
    "alu": {"opcode": 1, "args": ["function", "register", "register", "register"]},
    "alui": {"opcode": 2, "args": ["function", "register", "register", "imm13"]},
    "ldr": {"opcode": 3, "args": ["function", "register", "register", "imm13"]},
    "ldi": {"opcode": 4, "args": ["function", "register", "imm16"]},
    "str": {"opcode": 5, "args": ["function", "register", "register", "imm13"]},
    "set": {"opcode": 6, "args": ["function", "register", "register", "register"]},
    "bra": {
        "opcode": 7,
        "args": ["function", "register", "register", "imm13"],
        "relative": True,
    },
}


# Linked assembler implementation
#
# These definitions intentionally replace the early single-file prototypes
# above.  Keeping the original tables and data classes preserves the original
# assembler's instruction set and naming style.


def checkWord(word):
    word = word.strip()
    if word in aliases:
        return "alias"
    if word.endswith(":"):
        return "labelDef"
    if word.startswith("/"):
        return "labelUse"
    if word in registerAliases:
        return "register"
    if word.startswith("r") and word[1:].isdigit():
        return "register"
    if word in instructions:
        return "instruction"
    if word == "import":
        return "import"
    if word == "include":
        return "include"
    if word.startswith("<") and word.endswith(">"):
        return "library"
    if word == "function":
        return "function"
    if word == "return":
        return "functionEnd"
    if word == "call":
        return "call"
    return "value"


def tokenize(source, filename):
    output = []
    for lineNumber, line in enumerate(source.splitlines(), start=1):
        for tokenText, tokenType, column in tokenSplit(removeComments(line)):
            output.append(token(tokenType, tokenText, sourceLocation(filename, lineNumber, column)))
    return output


def convertValue(string):
    string = string.strip()
    if len(string) >= 2 and string[0] in ("'", '"') and string[-1] == string[0]:
        char = string[1:-1]
        if len(char) != 1:
            raise ValueError(f"Expected a single character, got {string}")
        return ord(char)
    return int(string, 0)


def getImports(statements):
    return [current for current in statements if current.kind in ("import", "include")]


def getFunctionCalls(statements):
    return [current for current in statements if current.kind == "call" and current.operands]


def resolveImport(file, imp, filesByName):
    if not imp.operands:
        raise ValueError(f"Missing path in {imp.kind} statement")
    rawName = imp.operands[0].text
    if rawName.startswith("<") and rawName.endswith(">"):
        path = (Path.cwd() / "libraries" / (rawName[1:-1] + ".lib")).resolve()
    else:
        path = Path(rawName[1:-1]) if rawName[:1] in ("'", '"') else Path(rawName)
        if not path.is_absolute():
            path = Path(file.filename).resolve().parent / path
        path = path.resolve()
    key = str(path)
    if key not in filesByName:
        raise FileNotFoundError(f"Could not resolve '{rawName}' from '{file.filename}'")
    return filesByName[key]


def removeComments(line):
    quote = None
    output = []
    for char in line:
        if quote is not None:
            if char == quote:
                quote = None
            output.append(char)
        elif char in ("'", '"'):
            quote = char
            output.append(char)
        elif char == "#":
            break
        else:
            output.append(char)
    return "".join(output)


def tokenSplit(line):
    output = []
    word = ""
    start = 0
    quote = None
    for i, char in enumerate(line):
        if quote is not None:
            word += char
            if char == quote:
                quote = None
        elif char in ("'", '"'):
            if not word:
                start = i
            quote = char
            word += char
        elif char.isspace():
            if word:
                output.append((word, checkWord(word), start))
                word = ""
        else:
            if not word:
                start = i
            word += char
    if word:
        output.append((word, checkWord(word), start))
    return output


def tokenParser(tokens):
    output = []
    i = 0
    while i < len(tokens):
        currentToken = tokens[i]
        if currentToken.type == "labelDef":
            output.append(statement("labelDef", currentToken.text, [], currentToken.location, 0))
            i += 1
            continue

        if currentToken.type == "alias":
            kind = "alias"
            expectedLen = len(aliases[currentToken.text]["input"])
        elif currentToken.type == "instruction":
            kind = "instruction"
            expectedLen = len(instructions[currentToken.text]["args"])
        elif currentToken.type == "import":
            kind, expectedLen = "import", 1
        elif currentToken.type == "include":
            kind, expectedLen = "include", 1
        elif currentToken.type == "function":
            kind, expectedLen = "function", 1
        elif currentToken.type == "functionEnd":
            kind, expectedLen = "functionEnd", 0
        elif currentToken.type == "call":
            kind, expectedLen = "call", 1
        else:
            raise ValueError(
                f"Unexpected token '{currentToken.text}' at "
                f"{currentToken.location.filename}:{currentToken.location.line}"
            )
        i += 1
        if kind == "import" and i + 1 < len(tokens) and tokens[i + 1].text == "as":
            expectedLen = 3

        operands = tokens[i:i + expectedLen]
        i += len(operands)
        if kind == "alias":
            length = len(aliases[currentToken.text]["output"]) * 4
        elif kind == "instruction":
            length = 4
        elif kind == "call":
            length = 12
        elif kind == "functionEnd":
            length = 4
        else:
            length = 0
        output.append(statement(kind, currentToken.text, list(operands), currentToken.location, length))
    return output


def findFilesUsed(program, fileName):
    filesChecked = {}

    def resolvePath(rawName, parent):
        if rawName.startswith("<") and rawName.endswith(">"):
            return (Path.cwd() / "libraries" / (rawName[1:-1] + ".lib")).resolve()
        rawPath = Path(rawName[1:-1])
        if not rawPath.is_absolute():
            rawPath = parent / rawPath
        return rawPath.resolve()

    def processFile(source, filename):
        path = str(Path(filename).resolve())
        if path in filesChecked:
            return
        parsed = tokenParser(tokenize(source, path))
        current = sourceFile(path, parsed, set(), {}, f"file{len(filesChecked)}")
        filesChecked[path] = current
        for imp in getImports(parsed):
            if not imp.operands:
                continue
            importedPath = resolvePath(imp.operands[0].text, Path(path).parent)
            importedKey = str(importedPath)
            current.imports.setdefault(importedKey, set()).add(imp.kind)
            if importedKey not in filesChecked:
                with open(importedPath, "r", encoding="utf-8") as sourceFileHandle:
                    processFile(sourceFileHandle.read(), importedPath)

    processFile(program, fileName)
    return list(filesChecked.values())


def getFunctionDefinitions(statements):
    output = {}
    currentName = None
    currentStatements = []
    currentLocation = None
    for current in statements:
        if current.kind == "function":
            if currentName is not None:
                raise ValueError(f"Function '{currentName}' was not terminated")
            if not current.operands or not current.operands[0].text.endswith(":"):
                raise ValueError(f"Invalid function declaration at {current.location.filename}:{current.location.line}")
            currentName = current.operands[0].text[:-1]
            currentStatements = [current]
            currentLocation = current.location
        elif current.kind == "functionEnd":
            if currentName is None:
                raise ValueError(f"Return outside a function at {current.location.filename}:{current.location.line}")
            if currentName in output:
                raise ValueError(f"Duplicate function '{currentName}' in '{current.location.filename}'")
            currentStatements.append(current)
            output[currentName] = function(currentName, currentStatements, currentLocation)
            currentName = None
            currentStatements = []
            currentLocation = None
        elif currentName is not None:
            currentStatements.append(current)
    if currentName is not None:
        raise ValueError(f"Function '{currentName}' was not terminated")
    return output


def getTopLevelStatements(statements):
    output = []
    inFunction = False
    for current in statements:
        if current.kind == "function":
            inFunction = True
        elif current.kind == "functionEnd":
            inFunction = False
        elif not inFunction and current.kind not in ("import", "include"):
            output.append(current)
    return output


def getImportAliases(file, filesByName):
    output = {}
    for imp in getImports(file.statements):
        if imp.kind != "import" or not imp.operands:
            continue
        rawName = imp.operands[0].text
        alias = imp.operands[2].text if len(imp.operands) >= 3 else Path(rawName[1:-1]).stem
        output[alias] = resolveImport(file, imp, filesByName)
    return output


def getNeededCode(files, fileName):
    filesByName = {str(Path(file.filename).resolve()): file for file in files}
    mainPath = str(Path(fileName).resolve())
    if mainPath not in filesByName:
        raise FileNotFoundError(f"Main file '{fileName}' was not found")

    includedFiles = []
    includedPaths = set()
    todo = [filesByName[mainPath]]
    while todo:
        current = todo.pop(0)
        currentPath = str(Path(current.filename).resolve())
        if currentPath in includedPaths:
            continue
        includedPaths.add(currentPath)
        includedFiles.append(current)
        for imp in getImports(current.statements):
            if imp.kind == "include":
                todo.append(resolveImport(current, imp, filesByName))

    output = [
        snippet(current.filename, "file", getTopLevelStatements(current.statements), current.filename)
        for current in includedFiles
    ]
    functionTodo = []
    importCache = {}

    def queueCalls(currentFile, statements):
        path = str(Path(currentFile.filename).resolve())
        if path not in importCache:
            importCache[path] = getImportAliases(currentFile, filesByName)
        imports = importCache[path]
        for call in getFunctionCalls(statements):
            callName = call.operands[0].text
            if "." in callName:
                alias, functionName = callName.split(".", 1)
                if alias not in imports:
                    raise ValueError(f"Unknown import alias '{alias}' at {call.location.filename}:{call.location.line}")
                targetFile = imports[alias]
            else:
                functionName = callName
                targetFile = currentFile
            functionTodo.append((targetFile, functionName))

    for current in includedFiles:
        queueCalls(current, getTopLevelStatements(current.statements))

    resolved = set()
    while functionTodo:
        targetFile, functionName = functionTodo.pop(0)
        key = (str(Path(targetFile.filename).resolve()), functionName)
        if key in resolved:
            continue
        resolved.add(key)
        functions = getFunctionDefinitions(targetFile.statements)
        if functionName not in functions:
            raise ValueError(f"Function '{functionName}' not found in '{targetFile.filename}'")
        currentFunction = functions[functionName]
        output.append(snippet(functionName, "function", currentFunction.statements, targetFile.filename))
        queueCalls(targetFile, currentFunction.statements)
    return output


def mergeSnippets(snippets, files):
    filesByName = {str(Path(file.filename).resolve()): file for file in files}
    fileIds = {path: f"file{index}" for index, path in enumerate(filesByName)}
    output = []

    def copyStatement(current, namespace):
        if current.kind == "labelDef":
            name = current.name[:-1]
            return statement("labelDef", f"{namespace}_{name}:", [], current.location, 0)
        operands = []
        for operand in current.operands:
            text = operand.text
            if operand.type == "labelUse":
                text = f"/{namespace}_{text[1:]}"
            operands.append(token(operand.type, text, operand.location))
        return statement(current.kind, current.name, operands, current.location, current.length)

    for item in snippets:
        path = str(Path(item.filename).resolve())
        file = filesByName[path]
        fileId = fileIds[path]
        if item.type == "file":
            namespace = f"__{fileId}"
            for current in item.statements:
                output.append(copyStatement(current, namespace))
        else:
            namespace = f"__{fileId}_{item.name}"
            functions = getFunctionDefinitions(file.statements)
            currentFunction = functions[item.name]
            output.append(statement("labelDef", f"__fn_{fileId}_{item.name}:", [], currentFunction.location, 0))
            for current in currentFunction.statements[1:-1]:
                output.append(copyStatement(current, namespace))
            # The function's closing `return` is not part of [1:-1]. Keep it
            # so lowerCalls can emit the jump through ra at the function end.
            output.append(currentFunction.statements[-1])
    return output


def lowerCalls(statements, files):
    filesByName = {str(Path(file.filename).resolve()): file for file in files}
    fileIds = {path: f"file{index}" for index, path in enumerate(filesByName)}
    output = []
    for current in statements:
        if current.kind == "call":
            if not current.operands:
                raise ValueError(f"Missing call target at {current.location.filename}:{current.location.line}")
            callName = current.operands[0].text
            sourcePath = str(Path(current.location.filename).resolve())
            sourceFile = filesByName[sourcePath]
            if "." in callName:
                alias, functionName = callName.split(".", 1)
                imports = getImportAliases(sourceFile, filesByName)
                if alias not in imports:
                    raise ValueError(f"Unknown import alias '{alias}' at {current.location.filename}:{current.location.line}")
                targetPath = str(Path(imports[alias].filename).resolve())
            else:
                functionName = callName
                targetPath = sourcePath
            label = f"__fn_{fileIds[targetPath]}_{functionName}"
            output.append(statement("call", "call", [token("labelUse", "/" + label, current.location)], current.location, 12))
        elif current.kind == "functionEnd":
            output.append(statement("instruction", "alu", [
                token("function", "f0", current.location),
                token("register", "pc", current.location),
                token("register", "ra", current.location),
                token("register", "zero", current.location),
            ], current.location, 4))
        elif current.kind not in ("function", "import", "include"):
            output.append(current)
    return output


def solveAliases(statements):
    output = []
    for current in statements:
        if current.kind != "alias":
            output.append(current)
            continue
        definition = aliases[current.name]
        for instruction in definition["output"]:
            operands = []
            for item in instruction[1:]:
                if item.startswith("$"):
                    sourceName = item[1:]
                    operands.append(current.operands[definition["input"].index(sourceName)])
                elif item.startswith("f"):
                    operands.append(token("function", item, current.location))
                elif item in registerAliases:
                    operands.append(token("register", item, current.location))
                else:
                    operands.append(token("value", item, current.location))
            output.append(statement("instruction", instruction[0], operands, current.location, 4))
    return output


def getStatementAddresses(statements):
    labels = {}
    addresses = []
    pc = 0
    for current in statements:
        addresses.append(pc)
        if current.kind == "labelDef":
            labels[current.name[:-1]] = pc
        else:
            pc += current.length
    return labels, addresses


def signedFits(value, bits):
    return -(1 << (bits - 1)) <= value < (1 << (bits - 1))


def relaxBranches(statements):
    output = list(statements)
    inverse = {"f0": "f1", "f1": "f0", "f2": "f3", "f3": "f2", "f4": "f5", "f5": "f4"}
    serial = 0
    while True:
        changed = False
        labels, addresses = getStatementAddresses(output)
        for i, current in enumerate(output):
            if current.kind in ("call", "longJump"):
                if not current.operands or current.operands[0].type != "labelUse":
                    continue
                target = labels[current.operands[0].text[1:]]
                addAddress = addresses[i] + current.length - 4
                offset = target - addAddress
                if not signedFits(offset, 16) and current.length == (12 if current.kind == "call" else 8):
                    current.length += 4
                    changed = True
            elif current.kind == "instruction" and current.name == "bra" and current.operands[-1].type == "labelUse":
                target = labels[current.operands[-1].text[1:]]
                offset = target - addresses[i]
                if not signedFits(offset, 13):
                    oldFunction = current.operands[0]
                    if oldFunction.text not in inverse:
                        raise ValueError(f"Cannot expand branch condition '{oldFunction.text}'")
                    serial += 1
                    skip = 4 + 8
                    guard = statement("farGuard", "bra", [
                        token("function", inverse[oldFunction.text], oldFunction.location),
                        current.operands[1], current.operands[2],
                        token("value", str(skip), current.operands[-1].location),
                    ], current.location, 4)
                    jump = statement("longJump", "longJump", [current.operands[-1]], current.location, 8)
                    output[i:i + 1] = [guard, jump]
                    changed = True
                    break
        if not changed:
            break
    # A long jump can grow after its guarding branch was created.
    for i, current in enumerate(output):
        if current.kind == "farGuard" and i + 1 < len(output) and output[i + 1].kind == "longJump":
            current.operands[-1].text = str(4 + output[i + 1].length)
    return output


def resolveLabels(statements):
    statements = relaxBranches(statements)
    labels, addresses = getStatementAddresses(statements)
    output = []
    for i, current in enumerate(statements):
        pc = addresses[i]
        if current.kind == "labelDef":
            continue
        if current.kind == "longJump":
            target = labels[current.operands[0].text[1:]]
            offset = target - (pc + current.length - 4)
            value = offset & 0xFFFFFFFF
            if current.length == 8:
                output.append(statement("instruction", "ldi", [
                    token("function", "f2", current.location), token("register", "t8", current.location),
                    token("value", str(offset), current.location),
                ], current.location, 4))
            else:
                output.append(statement("instruction", "ldi", [
                    token("function", "f1", current.location), token("register", "t8", current.location),
                    token("value", str((value >> 16) & 0xFFFF), current.location),
                ], current.location, 4))
                output.append(statement("instruction", "ldi", [
                    token("function", "f4", current.location), token("register", "t8", current.location),
                    token("value", str(value & 0xFFFF), current.location),
                ], current.location, 4))
            output.append(statement("instruction", "alu", [
                token("function", "f0", current.location), token("register", "pc", current.location),
                token("register", "pc", current.location), token("register", "t8", current.location),
            ], current.location, 4))
            continue
        if current.kind == "call":
            target = labels[current.operands[0].text[1:]]
            addAddress = pc + current.length - 4
            offset = target - addAddress
            if current.length == 12:
                output.append(statement("instruction", "ldi", [
                    token("function", "f2", current.location), token("register", "t8", current.location),
                    token("value", str(offset), current.location),
                ], current.location, 4))
            else:
                value = offset & 0xFFFFFFFF
                output.append(statement("instruction", "ldi", [
                    token("function", "f1", current.location), token("register", "t8", current.location),
                    token("value", str((value >> 16) & 0xFFFF), current.location),
                ], current.location, 4))
                output.append(statement("instruction", "ldi", [
                    token("function", "f4", current.location), token("register", "t8", current.location),
                    token("value", str(value & 0xFFFF), current.location),
                ], current.location, 4))
            output.append(statement("instruction", "alui", [
                token("function", "f0", current.location), token("register", "ra", current.location),
                token("register", "pc", current.location), token("value", "8", current.location),
            ], current.location, 4))
            output.append(statement("instruction", "alu", [
                token("function", "f0", current.location), token("register", "pc", current.location),
                token("register", "pc", current.location), token("register", "t8", current.location),
            ], current.location, 4))
            continue

        for operand in current.operands:
            if operand.type == "labelUse":
                label = operand.text[1:]
                target = labels[label]
                if current.name == "bra":
                    operand.text = str(target - pc)
                else:
                    operand.text = str(target)
                operand.type = "value"
        if current.kind == "farGuard":
            current.kind = "instruction"
        output.append(current)
    return output


def genBinaryDict(statements):
    output = {}
    currentAddress = 0
    for current in statements:
        if current.kind != "instruction":
            raise ValueError(f"Unlowered statement '{current.kind}' reached encoding")
        definition = instructions[current.name]
        if len(current.operands) != len(definition["args"]):
            raise ValueError(f"Wrong operand count for '{current.name}'")
        line = definition["opcode"]
        shift = 6
        for operand, operandType in zip(current.operands, definition["args"]):
            if operandType == "function":
                line |= (int(operand.text[1:], 0) & 0x7) << shift
                shift += 3
            elif operandType == "register":
                registerNumber = registerAliases[operand.text] if operand.text in registerAliases else int(operand.text[1:])
                line |= (registerNumber & 0x1F) << shift
                shift += 5
            elif operandType == "imm13":
                line |= (convertValue(operand.text) & 0x1FFF) << shift
                shift += 13
            elif operandType == "imm16":
                line |= (convertValue(operand.text) & 0xFFFF) << (shift + 2)
                shift += 18
            else:
                raise ValueError(f"Unsupported operand type '{operandType}'")
        line &= 0xFFFFFFFF
        output[currentAddress] = (line >> 24) & 0xFF
        output[currentAddress + 1] = (line >> 16) & 0xFF
        output[currentAddress + 2] = (line >> 8) & 0xFF
        output[currentAddress + 3] = line & 0xFF
        currentAddress += 4
    return output


def genByteArray(data):
    if not data:
        return b""
    startAddress = min(data)
    endAddress = max(data)
    output = bytearray(endAddress - startAddress + 1)
    for address, value in data.items():
        output[address - startAddress] = value
    return bytes(output)


def main():
    parser = argparse.ArgumentParser(description="SR32 assembler")
    parser.add_argument("input", help="Path to the .asm input file")
    parser.add_argument("output", help="Path to the .bin output file")
    args = parser.parse_args()
    try:
        with open(args.input, "r", encoding="utf-8") as inputFile:
            source = inputFile.read()
        files = findFilesUsed(source, args.input)
        snippets = getNeededCode(files, args.input)
        statements = mergeSnippets(snippets, files)
        statements = solveAliases(statements)
        statements = lowerCalls(statements, files)
        statements = resolveLabels(statements)
        binary = genByteArray(genBinaryDict(statements))
        with open(args.output, "wb") as outputFile:
            outputFile.write(binary)
    except (OSError, ValueError, KeyError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
