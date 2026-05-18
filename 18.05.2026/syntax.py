import tkinter as tk
import re

class RainbowSyntax:
    # Без жёлтого: красный, оранжевый, зелёный, синий, фиолетовый, голубой, маджента
    colors = ['#FF0000', '#FF7F00', '#00FF00', '#0000FF', '#4B0082', '#00FFFF', '#FF00FF']
    keywords = {'and','as','assert','break','class','continue','def','del','elif','else',
                'except','False','finally','for','from','global','if','import','in','is',
                'lambda','None','nonlocal','not','or','pass','raise','return','True','try',
                'while','with','yield'}
    operators = ['==','!=','<=','>=','+=','-=','*=','/=','%=','//','**','<<','>>','&','|','^','~']
    brackets = ['(',')','[',']','{','}']

    def __init__(self, text_widget):
        self.text = text_widget
        for i, col in enumerate(self.colors):
            self.text.tag_configure(f'rb{i}', foreground=col, font=('Courier', 10, 'bold'))
        self.text.tag_configure('str', foreground='#008080')
        self.text.tag_configure('cmt', foreground='#808080')
        self.text.tag_configure('num', foreground='#FF00FF')
        self.text.bind('<KeyRelease>', self.highlight)
        self.highlight()

    def highlight(self, event=None):
        for tag in self.text.tag_names():
            if tag.startswith('rb') or tag in ('str','cmt','num'):
                self.text.tag_delete(tag)
        for i, col in enumerate(self.colors):
            self.text.tag_configure(f'rb{i}', foreground=col, font=('Courier', 10, 'bold'))
        self.text.tag_configure('str', foreground='#008080')
        self.text.tag_configure('cmt', foreground='#808080')
        self.text.tag_configure('num', foreground='#FF00FF')

        content = self.text.get('1.0', 'end-1c')
        lines = content.split('\n')
        color_idx = 0
        for lineno, line in enumerate(lines, 1):
            pos = 0
            n = len(line)
            while pos < n:
                ch = line[pos]
                if ch.isspace():
                    pos += 1
                    continue
                if ch == '#':
                    self.text.tag_add('cmt', f'{lineno}.{pos}', f'{lineno}.end')
                    break
                if ch in "\"'":
                    end = pos + 1
                    while end < n and line[end] != ch:
                        if line[end] == '\\':
                            end += 1
                        end += 1
                    if end < n:
                        end += 1
                    self.text.tag_add('str', f'{lineno}.{pos}', f'{lineno}.{end}')
                    pos = end
                    continue
                if ch.isdigit():
                    start = pos
                    while pos < n and (line[pos].isdigit() or line[pos]=='.'):
                        pos += 1
                    self.text.tag_add('num', f'{lineno}.{start}', f'{lineno}.{pos}')
                    continue
                if ch.isalpha() or ch == '_':
                    start = pos
                    while pos < n and (line[pos].isalnum() or line[pos]=='_'):
                        pos += 1
                    word = line[start:pos]
                    if word in self.keywords:
                        tag = f'rb{color_idx % len(self.colors)}'
                        self.text.tag_add(tag, f'{lineno}.{start}', f'{lineno}.{pos}')
                        color_idx += 1
                    elif pos < n and line[pos] == '(':
                        tag = f'rb{color_idx % len(self.colors)}'
                        self.text.tag_add(tag, f'{lineno}.{start}', f'{lineno}.{pos}')
                        color_idx += 1
                    continue
                matched = False
                for op in self.operators:
                    if line.startswith(op, pos):
                        self.text.tag_add(f'rb{color_idx % len(self.colors)}', f'{lineno}.{pos}', f'{lineno}.{pos+len(op)}')
                        color_idx += 1
                        pos += len(op)
                        matched = True
                        break
                if matched: continue
                if ch in self.brackets:
                    self.text.tag_add(f'rb{color_idx % len(self.colors)}', f'{lineno}.{pos}', f'{lineno}.{pos+1}')
                    color_idx += 1
                    pos += 1
                    continue
                if ch in '=<>!+-*/%&|^~':
                    self.text.tag_add(f'rb{color_idx % len(self.colors)}', f'{lineno}.{pos}', f'{lineno}.{pos+1}')
                    color_idx += 1
                    pos += 1
                    continue
                pos += 1