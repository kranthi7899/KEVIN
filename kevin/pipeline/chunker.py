def chunk(text: str) -> list[str]:
    blocks = text.split("\n\n")
    result = []
    for block in blocks:
        non_empty_lines = [line for line in block.splitlines() if line.strip()]
        if len(non_empty_lines) >= 3:
            result.append(block.strip())
    return result
