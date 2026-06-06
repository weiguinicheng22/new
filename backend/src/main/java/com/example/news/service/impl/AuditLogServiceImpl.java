package com.example.news.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.dto.AuditLogVO;
import com.example.news.entity.AuditLog;
import com.example.news.mapper.AuditLogMapper;
import com.example.news.service.AuditLogService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.util.List;

@Service
@RequiredArgsConstructor
public class AuditLogServiceImpl implements AuditLogService {

    private final AuditLogMapper auditLogMapper;

    @Override
    public Page<AuditLogVO> listAuditLogs(long pageNumber, long pageSize, String module, String username) {
        LambdaQueryWrapper<AuditLog> wrapper = new LambdaQueryWrapper<AuditLog>()
                .eq(StringUtils.hasText(module), AuditLog::getModule, module)
                .like(StringUtils.hasText(username), AuditLog::getUsername, username)
                .orderByDesc(AuditLog::getCreateTime);

        Page<AuditLog> page = new Page<>(pageNumber, pageSize);
        Page<AuditLog> result = auditLogMapper.selectPage(page, wrapper);

        List<AuditLogVO> records = result.getRecords().stream().map(this::toVO).toList();
        Page<AuditLogVO> voPage = new Page<>(pageNumber, pageSize, result.getTotal());
        voPage.setRecords(records);
        return voPage;
    }

    private AuditLogVO toVO(AuditLog log) {
        AuditLogVO vo = new AuditLogVO();
        vo.setId(log.getId());
        vo.setUserId(log.getUserId());
        vo.setUsername(log.getUsername());
        vo.setModule(log.getModule());
        vo.setAction(log.getAction());
        vo.setRequestParams(log.getRequestParams());
        vo.setResponseResult(log.getResponseResult());
        vo.setIp(log.getIp());
        vo.setUserAgent(log.getUserAgent());
        vo.setCostTime(log.getCostTime());
        vo.setCreateTime(log.getCreateTime());
        return vo;
    }
}
