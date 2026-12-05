type SampleRow=Record<string,string>;
export function replySampleStatus(row:SampleRow):string{
 if(Number(row.total_count)===0)return '无该主题样本';
 if(Number(row.valid_duration_count)===0)return '无有效答复时长';
 if(Number(row.valid_duration_count)<10)return '样本不足10条';
 return '有效样本';
}
export function replyInterval(row:SampleRow,key:string):number|null{
 if(Number(row.valid_duration_count)<=0||!row[key]?.trim())return null;
 const value=Number(row[key]);return Number.isFinite(value)&&value>=0?value:null;
}
