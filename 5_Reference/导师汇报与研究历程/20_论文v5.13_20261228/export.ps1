$ErrorActionPreference='Stop'
$base=(Resolve-Path '5_Reference/05_交付件').Path
$file=Join-Path $base '毕业论文_蔡振辛_初稿v5.13_图版_20261228.docx'
$pdf=Join-Path $base '论文v5.13_排版校样.pdf'
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
try{
 $doc=$word.Documents.Open($file,$false,$false,$false)
 if($doc.ReadOnly){throw "readonly"}
 $doc.Repaginate()
 Write-Output $doc.TablesOfContents.Count
 foreach($toc in $doc.TablesOfContents){$toc.Update()}
 $doc.Repaginate()
 foreach($toc in $doc.TablesOfContents){$toc.UpdatePageNumbers()}
 $doc.Save()
 $doc.ExportAsFixedFormat($pdf,17)
 $doc.ComputeStatistics(2)
}finally{
 if($doc){$doc.Close(0)}
 $word.Quit()
}





