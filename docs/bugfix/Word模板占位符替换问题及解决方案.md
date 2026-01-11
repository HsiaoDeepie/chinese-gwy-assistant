# Word模板占位符替换问题及解决方案

## 问题描述

在征求意见复函功能中，使用python-docx处理Word模板时，发现某些占位符无法被正确替换。具体表现为：

1. **输入测试数据**：
   - 来文标题：测试标题
   - 主送单位：测试单位

2. **预期输出**：
   ```
   汉东省人民检察院

   测试标题

   测试单位：
   贵单位《测试标题》收悉，经研判，我单位无修改意见。

   汉东省人民检察院
   2026年1月11日
   ```

3. **实际输出（问题现象）**：
   ```
   LETTERHEAD

   测试标题

   ADDRESSEE:
   贵单位《测试标题》收悉，经研判，我单位无修改意见。

   AGENCY_NAME
   2026年1月11日
   ```

## 问题诊断

通过添加调试信息，发现问题的根本原因：

### 调试信息输出
```
调试信息 - 段落0替换前: LETTERHEAD
调试信息 - 段落完整文本: 'LETTERHEAD' (运行数量: 2)
调试信息 - 运行0文本: 'L' (长度: 1)
调试信息 - 运行1文本: 'ETTERHEAD' (长度: 9)
```

### 问题分析

1. **成功替换的占位符**（单个运行）：
   - `DOCUMENT_TITLE` - 运行0文本: `'DOCUMENT_TITLE'` (长度: 14)
   - `BODY` - 运行0文本: `'BODY'` (长度: 4)
   - `YYYY年MM月DD日` - 运行0文本: `'YYYY年MM月DD日'` (长度: 11)

2. **未替换的占位符**（被分割到多个运行）：
   - `LETTERHEAD` - 运行0文本: `'L'`，运行1文本: `'ETTERHEAD'`
   - `ADDRESSEE:` - 运行0文本: `'A'`，运行1文本: `'DDRESSEE:'`
   - `AGENCY_NAME` - 运行0文本: `'A'`，运行1文本: `'GENCY_NAME'`

## 根本原因

**Word将某些占位符文本分割到了多个运行（Run）中！**

这是因为Word文档的格式设置（字体、颜色等）可能导致文本被分割。例如：
- `LETTERHEAD`被分割为`'L'`和`'ETTERHEAD'`
- `ADDRESSEE:`被分割为`'A'`和`'DDRESSEE:'`
- `AGENCY_NAME`被分割为`'A'`和`'GENCY_NAME'`

## 解决方案

### 原方案（失败）
在**运行级别**进行替换：
```python
for run in paragraph.runs:
    original_text = run.text
    if placeholder in original_text:
        run.text = original_text.replace(placeholder, replacement)
```

### 新方案（成功）
在**段落级别**进行替换：
```python
# 1. 获取完整的段落文本
full_text = ''.join(run.text for run in paragraph.runs)

# 2. 在段落级别检查占位符
if placeholder in full_text:
    # 3. 在段落级别执行替换
    new_full_text = full_text.replace(placeholder, replacement)

    # 4. 清空段落并重新添加文本
    paragraph.clear()
    run = paragraph.add_run(new_full_text)

    # 5. 根据占位符类型设置字体
    set_fontstyle(run, ...)
```

### 具体实现

修改`utils/word_processor.py`中的`_replace_in_paragraph`方法：

```python
def _replace_in_paragraph(self, paragraph, replacements: Dict[str, str]):
    """在段落中替换占位符，保持字体格式 - 在段落级别处理被分割的占位符"""
    # 获取完整的段落文本
    full_text = ''.join(run.text for run in paragraph.runs)
    if not full_text:
        return

    # 检查是否需要替换
    needs_replacement = False
    matched_placeholder = None

    for placeholder in replacements.keys():
        # 检查各种形式的占位符（支持带冒号的变体）
        placeholder_variants = [
            placeholder,           # 原始形式，如 "ADDRESSEE"
            f"{placeholder}:",     # 带英文冒号，如 "ADDRESSEE:"
            f"{placeholder}：",    # 带中文冒号，如 "ADDRESSEE："
        ]

        for variant in placeholder_variants:
            if variant in full_text:
                needs_replacement = True
                matched_placeholder = placeholder
                break

        if needs_replacement:
            break

    if not needs_replacement:
        return

    # 在段落级别执行替换
    new_full_text = full_text
    for placeholder, replacement in replacements.items():
        # 检查各种形式的占位符
        placeholder_variants = [
            placeholder,           # 原始形式
            f"{placeholder}:",     # 带英文冒号
            f"{placeholder}：",    # 带中文冒号
        ]

        for variant in placeholder_variants:
            if variant in new_full_text:
                new_full_text = new_full_text.replace(variant, replacement)
                break

    # 如果文本没有变化，直接返回
    if new_full_text == full_text:
        return

    # 清空段落并重新添加文本
    paragraph.clear()

    # 根据占位符类型设置字体
    if matched_placeholder == "LETTERHEAD":
        # LETTERHEAD: 方正小标宋简体，红色，22号
        run = paragraph.add_run(new_full_text)
        set_fontstyle(run, font_size=22, font_family='方正小标宋简体', color=RGBColor(255, 0, 0))
    elif matched_placeholder == "AGENCY_NAME":
        # AGENCY_NAME: 仿宋_GB2312，黑色，16号
        run = paragraph.add_run(new_full_text)
        set_fontstyle(run, font_size=16, font_family='仿宋_GB2312')
    elif matched_placeholder == "DOCUMENT_TITLE":
        # DOCUMENT_TITLE: 方正小标宋简体，黑色，小二号(22号)
        run = paragraph.add_run(new_full_text)
        set_fontstyle(run, font_size=22, font_family='方正小标宋简体')
    elif matched_placeholder == "ADDRESSEE":
        # ADDRESSEE: 仿宋_GB2312，黑色，16号
        run = paragraph.add_run(new_full_text)
        set_fontstyle(run, font_size=16, font_family='仿宋_GB2312')
    elif matched_placeholder == "BODY":
        # BODY: 仿宋_GB2312，黑色，16号
        run = paragraph.add_run(new_full_text)
        set_fontstyle(run, font_size=16, font_family='仿宋_GB2312')
    elif matched_placeholder == "YYYY年MM月DD日":
        # 日期: 仿宋_GB2312，黑色，16号
        run = paragraph.add_run(new_full_text)
        set_fontstyle(run, font_size=16, font_family='仿宋_GB2312')
    else:
        # 默认情况
        paragraph.add_run(new_full_text)
```

## 字体设置函数

```python
def set_fontstyle(run: Run, font_size: int, font_family: str, color: RGBColor = None) -> None:
    """设置字体样式，参考正确实现"""
    run.font.size = Pt(font_size)
    run.font.name = font_family
    run.element.rPr.rFonts.set(qn('w:eastAsia'), font_family)
    if color:
        run.font.color.rgb = color
    else:
        run.font.color.rgb = RGBColor(0, 0, 0)  # 默认黑色
```

## 字体规格

| 占位符 | 字体 | 颜色 | 字号 | 说明 |
|--------|------|------|------|------|
| `LETTERHEAD` | 方正小标宋简体 | 红色 | 22号 | 单位名称（红色） |
| `DOCUMENT_TITLE` | 方正小标宋简体 | 黑色 | 22号 | 公文标题（小二号） |
| `AGENCY_NAME` | 仿宋_GB2312 | 黑色 | 16号 | 正文中的单位名称 |
| `ADDRESSEE` | 仿宋_GB2312 | 黑色 | 16号 | 主送单位 |
| `BODY` | 仿宋_GB2312 | 黑色 | 16号 | 公文内容 |
| `YYYY年MM月DD日` | 仿宋_GB2312 | 黑色 | 16号 | 日期 |

## 关键改进点

1. **段落级别处理**：解决Word将文本分割到多个运行的问题
2. **支持占位符变体**：支持带冒号的占位符（`ADDRESSEE:`和`ADDRESSEE：`）
3. **字体保持**：替换后保持正确的字体、大小和颜色
4. **性能优化**：只在需要时进行替换操作

## 测试验证

修复后测试输出：
```
汉东省人民检察院

测试标题

测试单位：
贵单位《测试标题》收悉，经研判，我单位无修改意见。

汉东省人民检察院
2026年1月11日
```

所有占位符都被正确替换，字体格式保持正确。

## 经验教训

1. **Word文档结构复杂**：Word可能因格式设置将文本分割到多个运行中
2. **调试是关键**：通过添加详细的调试信息快速定位问题
3. **段落级别操作**：处理Word文档时，在段落级别操作比在运行级别更可靠
4. **支持变体**：实际模板中的占位符可能有不同形式（如带冒号）

## 相关文件

- `utils/word_processor.py` - Word模板处理器
- `widgets/consultation_response_widget.py` - 征求意见复函界面
- `docs/征求意见复函功能说明.md` - 功能说明文档

## 日期

2026年1月11日