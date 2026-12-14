from logic_ledger import *
if __name__=='__main__':
    for j,i in enumerate((6,16,18,20,22,34)):
        if j%2:ledger(i)
        run_slice(i,'bare')
        if not j%2:ledger(i)
