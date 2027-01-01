from pathlib import Path
import re, sys

root=Path(sys.argv[1] if len(sys.argv)>1 else '/src/app')
controller=root/'app/Http/Controllers/Api/V1/Admin/MediaUploadController.php'
php=controller.read_text(encoding='utf-8')

for method_name,permission in [
    ('uploadMissionMedia','missions.manage'),
    ('uploadProjectMedia','projects.manage'),
    ('uploadCourseMedia','training.manage'),
    ('uploadYouthMedia','youth_activities.manage'),
]:
    start=php.find(' public function '+method_name+'(')
    if start<0:
        raise SystemExit('Missing '+method_name+' upload method')
    end=php.find('\n }',start)
    if end<0:
        raise SystemExit('Missing end of '+method_name)
    method=php[start:end]

    # Resolve the active GLD assignment permissions without removing territorial checks.
    if method_name in ('uploadMissionMedia','uploadProjectMedia'):
        old=f"$user && $user->can('{permission}')"
        query=f"""$user && DB::table('user_assignments as ua')
   ->join('roles as r','r.id','=','ua.role_id')
   ->join('permission_role as pr','pr.role_id','=','r.id')
   ->join('permissions as p','p.id','=','pr.permission_id')
   ->where('ua.user_id',$user->id)->where('ua.is_active',true)
   ->where('p.code','{permission}')
   ->where(function($q){{$q->whereNull('ua.starts_at')->orWhereDate('ua.starts_at','<=',today());}})
   ->where(function($q){{$q->whereNull('ua.ends_at')->orWhereDate('ua.ends_at','>=',today());}})
   ->exists()"""
        if old in method:
            method=method.replace(old,query,1)
        elif f"where('p.code','{permission}')" not in method:
            raise SystemExit('Permission guard not recognized in '+method_name)

    method=method.replace("'publicly_approved'=>false","'publicly_approved'=>true")
    method=method.replace("'uploaded_by'=>$user->id,","'uploaded_by'=>$user->id,'approved_by'=>$user->id,'approved_at'=>now(),")
    method=re.sub(r"'message'=>'.*?en attente de validation.*?',", "'message'=>'Média enregistré. Il apparaît sur le site public dès que la fiche est publiée.',", method)
    method=re.sub(r"'message'=>'.*?en privé.*?',", "'message'=>'Média enregistré. Il apparaît sur le site public dès que la fiche est publiée.',", method)

    if "'publicly_approved'=>true" not in method:
        raise SystemExit('Public media flag not installed in '+method_name)
    if "'approved_at'=>now()" not in method:
        raise SystemExit('Approval timestamp not installed in '+method_name)
    php=php[:start]+method+php[end:]

controller.write_text(php,encoding='utf-8')
print('Mission, project, course and youth uploads now follow the public status of their parent record.')
print('Active GLD permissions and territorial checks are retained; no separate media approval step is required.')
