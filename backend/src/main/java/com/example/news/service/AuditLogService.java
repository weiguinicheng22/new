package com.example.news.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.dto.AuditLogVO;

public interface AuditLogService {

    Page<AuditLogVO> listAuditLogs(long page, long pageSize, String module, String username);
}
