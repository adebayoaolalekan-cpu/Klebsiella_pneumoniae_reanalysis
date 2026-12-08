import pandas as pd

bs_raw = """17134 SAMN34177920 Escherichia coli
17121 SAMN34177919 Morganella morganii
16915 SAMN34177918 Klebsiella quasipneumoniae
16888 SAMN34177917 Enterobacter bugandensis
17148 SAMN34101138 Klebsiella pneumoniae
17138 SAMN34101137 Klebsiella quasipneumoniae
17131 SAMN34101136 Klebsiella pneumoniae
17130 SAMN34101135 Klebsiella pneumoniae
17129 SAMN34101134 Enterobacter hormaechei
17128 SAMN34101133 Klebsiella pneumoniae
17127 SAMN34101132 Klebsiella pneumoniae
17126 SAMN34101131 Klebsiella pneumoniae
17125 SAMN34101130 Escherichia coli
17124 SAMN34101129 Klebsiella pneumoniae
17123 SAMN34101128 Enterobacter cloacae
17122 SAMN34101127 Escherichia coli
17120 SAMN34101126 Serratia ureilytica
17119 SAMN34101125 Serratia ureilytica
17118 SAMN34101124 Serratia ureilytica
16931 SAMN34101123 Klebsiella pneumoniae
16928 SAMN34101122 Serratia ureilytica
16926 SAMN34101121 Enterobacter cloacae
16925 SAMN34101120 Enterobacter cloacae
16924 SAMN34101119 Klebsiella pneumoniae
16923 SAMN34101118 Klebsiella quasipneumoniae
16920 SAMN34101117 Pseudomonas aeruginosa
16918 SAMN34101116 Citrobacter freundii
16904 SAMN34101115 Enterobacter cloacae
16898 SAMN34101114 Enterobacter cloacae
16897 SAMN34101113 Escherichia coli
16896 SAMN34101112 Escherichia coli
16894 SAMN34101111 Klebsiella quasipneumoniae
16893 SAMN34101110 Citrobacter freundii
16891 SAMN34101109 Klebsiella pneumoniae
16890 SAMN34101108 Klebsiella pneumoniae
16886 SAMN34101107 Klebsiella quasipneumoniae
16883 SAMN34101106 Enterobacter cloacae
16880 SAMN34101105 Enterobacter cloacae
16878 SAMN34101104 Enterobacter cloacae
16877 SAMN34101103 Escherichia coli
16874 SAMN34101102 Klebsiella pneumoniae
16873 SAMN34101101 Enterobacter cloacae
16872 SAMN34101100 Klebsiella quasipneumoniae
16871 SAMN34101099 Klebsiella pneumoniae
16870 SAMN34101098 Klebsiella pneumoniae
16866 SAMN34101097 Klebsiella quasipneumoniae
16865 SAMN34101096 Klebsiella pneumoniae
16864 SAMN34101095 Klebsiella quasipneumoniae
16863 SAMN34101094 Klebsiella quasipneumoniae
16861 SAMN34101093 Klebsiella quasipneumoniae
16860 SAMN34101092 Klebsiella pneumoniae
16859 SAMN34101091 Klebsiella quasipneumoniae
16847 SAMN34101090 Escherichia coli"""

rows=[]
for line in bs_raw.strip().split('\n'):
    parts=line.split(); rows.append({'LabID':int(parts[0]),'BioSample':parts[1],'NCBI_organism':' '.join(parts[2:])})
bs=pd.DataFrame(rows)
print('BioSample records:',len(bs))

p='/mnt/user-data/uploads/25cb9f6f-41598_2023_37621_MOESM1_ESM.xls'
d=pd.read_excel(p,sheet_name='Isolate ID and AMR genes',header=0)
d.columns=[str(c).strip() for c in d.columns]
d=d.rename(columns={'Lab ID':'LabID','Organism by WGS':'Paper_organism','MLST (large scheme  unless specified)':'MLST'})
d['LabID']=pd.to_numeric(d['LabID'],errors='coerce').astype('Int64')
print('Supplementary rows:',len(d))

m=d.merge(bs,on='LabID',how='outer',indicator=True)
print()
print('=== JOIN ===')
print(m['_merge'].value_counts().to_string())
print()
print('=== IN BIOPROJECT BUT NOT IN THE PAPER (extra deposits) ===')
for _,r in m[m['_merge']=='right_only'].iterrows():
    print(f"  {r['LabID']}  {r['BioSample']}  {r['NCBI_organism']}")
print()
print('=== IN THE PAPER BUT NO BIOSAMPLE ===')
x=m[m['_merge']=='left_only']
print('  none' if len(x)==0 else x[['LabID','Paper_organism']].to_string(index=False))
print()
both=m[m['_merge']=='both'].copy()
both['Paper_organism']=both['Paper_organism'].astype(str).str.strip()
def norm(s):
    s=str(s).replace(' subsp. cloacae','').strip(); return s
dis=both[both.apply(lambda r: norm(r['Paper_organism'])!=norm(r['NCBI_organism']),axis=1)]
print('=== SPECIES DISAGREEMENTS, PAPER vs NCBI ===')
if len(dis)==0: print('  none')
for _,r in dis.iterrows():
    print(f"  {r['LabID']}  {r['BioSample']}  paper: {r['Paper_organism']:<36} NCBI: {r['NCBI_organism']}   MLST: {str(r['MLST']).strip()}")

both.to_csv('medugu_manifest.csv',index=False)
kp=both[both['Paper_organism']=='Klebsiella pneumoniae']
print()
print('=== STRICT K. PNEUMONIAE PER THE PAPER, WITH BIOSAMPLES ===')
print(f'  n = {len(kp)}')
ctx=pd.to_numeric(kp['blaCTX-M-15'],errors='coerce').fillna(0).gt(0)
print(f'  blaCTX-M-15 positive: {int(ctx.sum())}')
flag=kp[kp['NCBI_organism']!='Klebsiella pneumoniae']
print(f'  of which contradicted by NCBI: {len(flag)}')
for _,r in flag.iterrows():
    print(f"    {r['LabID']} {r['BioSample']} NCBI says {r['NCBI_organism']}")
print()
print('  After excluding NCBI-contradicted isolates:')
clean=kp[kp['NCBI_organism']=='Klebsiella pneumoniae']
c2=pd.to_numeric(clean['blaCTX-M-15'],errors='coerce').fillna(0).gt(0)
nd=(pd.to_numeric(clean['blaNDM-1'],errors='coerce').fillna(0).gt(0)|pd.to_numeric(clean['blaNDM-5'],errors='coerce').fillna(0).gt(0))
print(f'    strict K. pneumoniae: {len(clean)}')
print(f'    blaCTX-M-15 positive: {int(c2.sum())}')
print(f'    carbapenemase positive: {int(nd.sum())}')
