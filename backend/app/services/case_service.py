from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.case import Case, UploadedFile, Evidence, CaseStatus

class CaseService:
    def __init__(self, db: Session):
        self.db = db
        self._ai_service = None
    
    @property
    def ai_service(self):
        """延迟加载 AIService，仅在需要时初始化"""
        if self._ai_service is None:
            from app.services.ai_service import AIService
            self._ai_service = AIService()
        return self._ai_service
    
    def _get_confidence_level(self, score: float) -> str:
        """根据置信度分数返回等级"""
        if score >= 0.8:
            return "高"
        elif score >= 0.6:
            return "中"
        else:
            return "低"
    
    def start_analysis(self, case_id: int) -> Dict[str, Any]:
        """开始案件分析"""
        # 获取案件信息
        case = self.db.query(Case).filter(Case.id == case_id).first()
        if not case:
            raise Exception("案件不存在")
        
        # 更新状态为分析中
        case.status = CaseStatus.ANALYZING
        self.db.commit()
        
        try:
            # 获取案件文件
            files = self.db.query(UploadedFile).filter(UploadedFile.case_id == case_id).all()
            
            if not files:
                raise Exception("案件没有上传文件")
            
            # 分析每个文件
            all_evidences = []
            for file in files:
                try:
                    # 提取文件文本
                    text_content = self.ai_service.extract_text_from_file(
                        file.file_path, 
                        file.file_type
                    )
                    
                    # AI分析
                    analysis_result = self.ai_service.analyze_evidence(
                        text_content, 
                        case.description or ""
                    )
                    
                    # 保存证据信息
                    evidence = Evidence(
                        evidence_name=analysis_result.get("evidence_name", "待确认证据"),
                        proof_purpose=analysis_result.get("proof_purpose", "需要人工确认"),
                        evidence_type=analysis_result.get("evidence_type", "其他"),
                        confidence_score=analysis_result.get("confidence_score", 0.5),
                        file_id=file.id,
                        case_id=case_id
                    )
                    
                    self.db.add(evidence)
                    # 及时落库，便于进度查询
                    self.db.commit()
                    self.db.refresh(evidence)
                    all_evidences.append(analysis_result)
                    
                except Exception as e:
                    # 记录错误但继续处理其他文件
                    print(f"文件 {file.original_name} 分析失败: {str(e)}")
                    continue
            
            # 更新案件状态为已完成
            case.status = CaseStatus.COMPLETED
            self.db.commit()
            
            return {
                "status": "completed",
                "evidence_count": len(all_evidences),
                "evidences": all_evidences
            }
            
        except Exception as e:
            # 分析失败，恢复状态
            case.status = CaseStatus.ANALYZING
            self.db.commit()
            raise Exception(f"分析失败: {str(e)}")
    
    def get_analysis_progress(self, case_id: int) -> Dict[str, Any]:
        """获取分析进度"""
        case = self.db.query(Case).filter(Case.id == case_id).first()
        if not case:
            raise Exception("案件不存在")
        
        # 统计已分析的文件数量
        total_files = self.db.query(UploadedFile).filter(UploadedFile.case_id == case_id).count()
        analyzed_files = self.db.query(Evidence).filter(Evidence.case_id == case_id).count()
        
        progress = (analyzed_files / total_files * 100) if total_files > 0 else 0
        
        return {
            "status": case.status.value,
            "progress": progress,
            "total_files": total_files,
            "analyzed_files": analyzed_files
        }
    
    def get_case_evidences(self, case_id: int) -> List[Dict[str, Any]]:
        """获取案件证据列表（按关联度从高到低排序）"""
        evidences = self.db.query(Evidence).filter(Evidence.case_id == case_id).order_by(
            Evidence.confidence_score.desc()
        ).all()
        
        # 分离相关证据和无关证据（置信度 < 0.3 视为无关）
        relevant = []
        irrelevant = []
        
        for evidence in evidences:
            item = {
                "id": evidence.id,
                "evidence_name": evidence.evidence_name,
                "proof_purpose": evidence.proof_purpose,
                "evidence_type": evidence.evidence_type,
                "confidence_score": evidence.confidence_score,
                "confidence_level": self._get_confidence_level(evidence.confidence_score),
                "file_id": evidence.file_id,
                "page_number": evidence.page_number,
                "created_at": evidence.created_at.isoformat(),
                "updated_at": evidence.updated_at.isoformat() if evidence.updated_at else None,
                "is_relevant": evidence.confidence_score >= 0.3
            }
            
            if evidence.confidence_score >= 0.3:
                relevant.append(item)
            else:
                irrelevant.append(item)
        
        # 返回结果：相关证据在前，无关证据在后（带标记）
        return relevant + irrelevant
    
    def update_evidence(self, evidence_id: int, user_id: int, updates: Dict[str, Any]) -> Dict[str, Any]:
        """更新证据信息"""
        evidence = self.db.query(Evidence).filter(Evidence.id == evidence_id).first()
        if not evidence:
            raise Exception("证据不存在")
        
        # 验证权限（通过案件关联）
        case = self.db.query(Case).filter(
            Case.id == evidence.case_id,
            Case.user_id == user_id
        ).first()
        
        if not case:
            raise Exception("无权限修改此证据")
        
        # 更新字段
        if "evidence_name" in updates:
            evidence.evidence_name = updates["evidence_name"]
        if "proof_purpose" in updates:
            evidence.proof_purpose = updates["proof_purpose"]
        if "evidence_type" in updates:
            evidence.evidence_type = updates["evidence_type"]
        
        self.db.commit()
        self.db.refresh(evidence)
        
        return {
            "id": evidence.id,
            "evidence_name": evidence.evidence_name,
            "proof_purpose": evidence.proof_purpose,
            "evidence_type": evidence.evidence_type,
            "confidence_score": evidence.confidence_score,
            "updated_at": evidence.updated_at.isoformat()
        }
