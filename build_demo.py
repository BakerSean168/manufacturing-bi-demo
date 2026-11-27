from pathlib import Path
from datetime import date,timedelta
import csv,json,random,base64,hashlib,uuid
ROOT=Path(__file__).resolve().parent
NAME='ManufacturingBI'
R=ROOT/(NAME+'.Report'); S=ROOT/(NAME+'.SemanticModel')
BASE='https://developer.microsoft.com/json-schemas/fabric/'
DEF=BASE+'item/report/definition/'
def write(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def schema(path,relative,obj): write(path,{'$schema':BASE+relative,**obj})
def uid(s): return hashlib.sha1(s.encode()).hexdigest()[:20]
cols=['batch_id','production_date','production_line','product','shift','produced_qty','defect_qty','cost_cny','month']
def csvwrite(path,rows):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow(cols[:-1]);w.writerows(rows)
r=random.Random(20261127);raw=[]
lines=['Line A','Line B','Line C']; products=['Polymer A','Polymer B','Composite C']
for day in range(90):
 d=date(2026,8,1)+timedelta(days=day)
 for i,line in enumerate(lines):
  for j,shift in enumerate(['Day','Night']):
   product=products[(day+i+j)%3]; qty=r.randint(680,1120)+i*50; rate=(0.013+i*0.008+j*0.004)+(0.025 if i==2 and 42<=day<=56 else 0); defects=round(qty*max(0.003,rate+r.uniform(-0.005,0.005))); cost=qty*(4.2+products.index(product)*0.85)+r.randint(150,330)
   raw.append([f'B{day:02d}{i}{j}',str(d),line,product,shift,str(qty),str(defects),f'{cost:.2f}'])
raw[3][2]=' '+raw[3][2]+' ';raw[20][3]=' '+raw[20][3]+' '
raw += [raw[0].copy(),['BAD1','2026-08-10','Line A','Polymer A','Day','200','300','1000'],['BAD2','2026-08-10','Line B','Polymer A','Day','','4','1000']]
csvwrite(ROOT/'data/raw_production.csv',raw)
clean=[]; rejects=[]; seen=set()
for row in raw:
 row=[v.strip() for v in row]
 try:
  batch,d,line,product,shift,qty,defect,cost=row
  d=date.fromisoformat(d);qty=int(qty);defect=int(defect);cost=float(cost)
  if batch in seen: raise ValueError('duplicate batch_id')
  if not (line in lines and product in products and shift in ['Day','Night'] and qty>0 and 0<=defect<=qty and cost>=0): raise ValueError('invalid business value')
  seen.add(batch);clean.append([batch,str(d),line,product,shift,str(qty),str(defect),f'{cost:.2f}'])
 except ValueError as e: rejects.append({'row':row,'reason':str(e)})
csvwrite(ROOT/'data/production.csv',clean)
write(ROOT/'data/rejected_rows.json',rejects)
qty=sum(int(x[5]) for x in clean); defects=sum(int(x[6]) for x in clean); cost=round(sum(float(x[7]) for x in clean),2)
assert len(raw)==543 and len(clean)==540 and len(rejects)==3
summary={'raw_rows':len(raw),'clean_rows':len(clean),'rejected_rows':len(rejects),'total_output':qty,'defects':defects,'yield_rate':(qty-defects)/qty,'total_cost_cny':cost,'cost_per_unit':cost/qty}
write(ROOT/'data/expected_kpis.json',summary)
encoded=base64.b64encode(json.dumps(clean,separators=(',',':')).encode()).decode()
strcols=','.join('"'+c+'"' for c in cols[:-1]); types='{{"batch_id", type text}, {"production_date", type date}, {"production_line", type text}, {"product", type text}, {"shift", type text}, {"produced_qty", Int64.Type}, {"defect_qty", Int64.Type}, {"cost_cny", type number}}'
source=['let',f'    Source = Table.FromRows(Json.Document(Binary.FromText("{encoded}", BinaryEncoding.Base64)), {{{strcols}}}),',f'    Typed = Table.TransformColumnTypes(Source, {types}, "en-US"),','    Month = Table.AddColumn(Typed, "month", each Date.ToText([production_date], "yyyy-MM"), type text)','in','    Month']
measure_defs=[('Total Output','SUM(Production[produced_qty])','#,0'),('Defective Units','SUM(Production[defect_qty])','#,0'),('Yield Rate','DIVIDE([Total Output] - [Defective Units], [Total Output])','0.00%'),('Defect Rate','DIVIDE([Defective Units], [Total Output])','0.00%'),('Total Cost','SUM(Production[cost_cny])','"CNY "#,0'),('Cost per Unit','DIVIDE([Total Cost], [Total Output])','"CNY "0.00')]
model_columns=[]
for c,t in zip(cols,['string','dateTime','string','string','string','int64','int64','double','string']):
 col={'name':c,'dataType':t,'sourceColumn':c,'summarizeBy':'none','lineageTag':str(uuid.uuid5(uuid.NAMESPACE_URL,'manufacturing/column/'+c))}
 if t=='dateTime': col['formatString']='yyyy-MM-dd'
 model_columns.append(col)
model={'name':NAME,'compatibilityLevel':1600,'model':{'culture':'en-US','sourceQueryCulture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','dataAccessOptions':{'legacyRedirects':True,'returnErrorValuesAsNull':True},'tables':[{'name':'Production','lineageTag':str(uuid.uuid5(uuid.NAMESPACE_URL,'manufacturing/table/production')),'columns':model_columns,'measures':[{'name':n,'expression':e,'formatString':f,'lineageTag':str(uuid.uuid5(uuid.NAMESPACE_URL,'manufacturing/measure/'+n))} for n,e,f in measure_defs],'partitions':[{'name':'Production','mode':'import','source':{'type':'m','expression':source}}]}],'annotations':[{'name':'PBI_QueryOrder','value':'["Production"]'},{'name':'__PBI_TimeIntelligenceEnabled','value':'0'}]}}
schema(ROOT/(NAME+'.pbip'),'pbip/pbipProperties/1.0.0/schema.json',{'version':'1.0','artifacts':[{'report':{'path':NAME+'.Report'}}],'settings':{'enableAutoRecovery':True}})
schema(R/'definition.pbir','item/report/definitionProperties/2.0.0/schema.json',{'version':'4.0','datasetReference':{'byPath':{'path':'../'+NAME+'.SemanticModel'}}})
schema(S/'definition.pbism','item/semanticModel/definitionProperties/1.0.0/schema.json',{'version':'4.2','settings':{'qnaEnabled':False}})
write(S/'model.bim',model)
def report(path,family,version,obj):write(path,{'$schema':DEF+family+'/'+version+'/schema.json',**obj})
D=R/'definition'; report(D/'version.json','versionMetadata','1.0.0',{'version':'2.0.0'})
report(D/'report.json','report','3.0.0',{'themeCollection':{},'settings':{'useEnhancedTooltips':True,'useDefaultAggregateDisplayName':True}})
page=uid('production overview'); P=D/'pages'/page
report(D/'pages/pages.json','pagesMetadata','1.0.0',{'pageOrder':[page],'activePageName':page})
report(P/'page.json','page','2.0.0',{'name':page,'displayName':'Production overview','displayOption':'FitToPage','height':820,'width':1280})
order=0
def proj(name,kind='Column',active=False):
 return {'field':{kind:{'Expression':{'SourceRef':{'Entity':'Production'}},'Property':name}},'queryRef':'Production.'+name,'nativeQueryRef':name,**({'active':True} if active else {})}
def visual(key,typ,x,y,w,h,state=None,objects=None,sort=None):
 global order
 vid=uid(key);v={'visualType':typ}
 if state is not None:
  v['query']={'queryState':{role:{'projections':items} for role,items in state.items()}}
  if sort: v['query']['sortDefinition']={'sort':[{'field':proj(sort[0],sort[1])['field'],'direction':sort[2]}]}
 if objects: v['objects']=objects
 v['drillFilterOtherVisuals']=True
 report(P/'visuals'/vid/'visual.json','visualContainer','2.7.0',{'name':vid,'position':{'x':x,'y':y,'z':order,'height':h,'width':w,'tabOrder':order},'visual':v}); order+=1
visual('title','textbox',20,8,1240,46,objects={'general':[{'properties':{'paragraphs':[{'textRuns':[{'value':'Manufacturing | Production & Quality  -  Synthetic demo data','textStyle':{'fontSize':'20pt','fontWeight':'bold','color':'#193A51'}}]}]}}]})
for field,x in zip(['month','production_line','product'],[20,437,854]): visual('slicer'+field,'slicer',x,58,406,85,{'Values':[proj(field,active=True)]})
for n,x in zip(['Total Output','Yield Rate','Total Cost','Cost per Unit'],[20,333,646,959]): visual(n,'cardVisual',x,151,300,106,{'Data':[proj(n,'Measure')]})
visual('trend','lineChart',20,270,720,256,{'Category':[proj('production_date',active=True)],'Y':[proj('Total Output','Measure')]},sort=('production_date','Column','Ascending'))
visual('line-output','columnChart',752,270,508,256,{'Category':[proj('production_line',active=True)],'Y':[proj('Total Output','Measure')]})
visual('defect','barChart',20,540,500,260,{'Category':[proj('product',active=True)],'Y':[proj('Defect Rate','Measure')]},sort=('Defect Rate','Measure','Descending'))
visual('details','tableEx',532,540,728,260,{'Values':[proj('production_line'),proj('product'),proj('Total Output','Measure'),proj('Defective Units','Measure'),proj('Yield Rate','Measure'),proj('Total Cost','Measure')]})
(ROOT/'power-query').mkdir(exist_ok=True)
(ROOT/'power-query/embedded.m').write_text('\n'.join(source)+'\n',encoding='utf-8')
(ROOT/'power-query/postgresql.m').write_text('''let
    Source = PostgreSQL.Database("localhost:55432", "manufacturing", [Query="select batch_id, production_date, production_line, product, shift, produced_qty, defect_qty, cost_cny from public.production"]),
    Typed = Table.TransformColumnTypes(Source, '''+types+''', "en-US"),
    Month = Table.AddColumn(Typed, "month", each Date.ToText([production_date], "yyyy-MM"), type text)
in
    Month
''',encoding='utf-8')
(ROOT/'power-query/measures.dax').write_text('\n\n'.join(f'{n} = {e}' for n,e,_ in measure_defs)+'\n',encoding='utf-8')
for f in P.glob('visuals/*/visual.json'):
 v=json.loads(f.read_text()); assert f.parent.name==v['name']; pos=v['position']; assert pos['x']+pos['width']<=1280 and pos['y']+pos['height']<=820
 for role in v['visual'].get('query',{}).get('queryState',{}).values():
  for q in role['projections']:
   kind,field=next(iter(q['field'].items())); assert field['Expression']['SourceRef']['Entity']=='Production'; assert field['Property'] in (cols if kind=='Column' else [m[0] for m in measure_defs])
print(json.dumps(summary,indent=2));print('Visuals:',order)
