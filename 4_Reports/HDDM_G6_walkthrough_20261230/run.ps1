$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
New-Item -ItemType Directory pilot,main
python -X utf8 prepare.py *> prep.log
if ($LASTEXITCODE) {throw 'prepare'}
$image='sha256:9ea3d957ee1abfdc971acf30394abef7e4e395dfb8555d62cca406c08d529c01'
$opts=@('--pull=never','--network','none','-e','OPENBLAS_NUM_THREADS=1','-e','OMP_NUM_THREADS=1','-v',"${PWD}:/work",'-w','/work',$image,'python','-u')
docker run --rm @opts fit.py pilot 0 *> pilot/run.log
if ($LASTEXITCODE) {throw 'pilot'}
$ids=1..4|ForEach-Object {docker run -d @opts fit.py main $_}
$i=0
foreach($id in $ids){
 $i++
 $code=docker wait $id
 docker logs $id *> "main/chain$i.log"
 if ($code -ne '0') {throw 'main'}
 docker rm $id
}
docker run --rm @opts check.py *> check.log
if ($LASTEXITCODE) {throw 'check'}
