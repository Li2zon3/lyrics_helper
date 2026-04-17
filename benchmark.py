import timeit
import re

names = ['<h3 class="t"><a href="url" target="_blank">Song <em>Name</em></a></h3>'] * 10000

def original():
    for name in names:
        t = re.compile(r'blank">.+').findall(str(name))
        t1 = re.sub(r'</a></h3>|blank">|<em>|</em>|<!--s-text-->|<!--/s-text-->', '', t[0])

def optimized():
    pattern = re.compile(r'blank">.+')
    sub_pattern = re.compile(r'</a></h3>|blank">|<em>|</em>|<!--s-text-->|<!--/s-text-->')
    for name in names:
        t = pattern.findall(str(name))
        t1 = sub_pattern.sub('', t[0])

print(f"Original:  {timeit.timeit(original, number=100):.4f} seconds")
print(f"Optimized: {timeit.timeit(optimized, number=100):.4f} seconds")
