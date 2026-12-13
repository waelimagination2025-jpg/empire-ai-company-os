from pydantic import BaseModel,Field
class CompanyIn(BaseModel): name:str=Field(min_length=1,max_length=120); slug:str=Field(min_length=2,max_length=80,pattern=r'^[a-z0-9-]+$')
class DepartmentIn(BaseModel): name:str=Field(min_length=1,max_length=100)
class AgentIn(BaseModel): name:str=Field(min_length=1,max_length=100); role:str=Field(min_length=1,max_length=120); department_id:int|None=None; capabilities:str=''; autonomy_level:int=Field(default=1,ge=0,le=3)
class TaskIn(BaseModel): title:str=Field(min_length=1,max_length=200); description:str=Field(min_length=1,max_length=5000); risk:str='low'
class ApprovalIn(BaseModel): decision:str; note:str=''
class WorkflowIn(BaseModel): name:str; definition:str
