def foo(x,y):
    x = 3
    y = 2
    return x, y


x = 42
y = 66
print "x = ", x, ", y = ", y
x, y = foo(x, y)
print "x = ", x, ", y = ", y
