package com.example.news.unit;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.dto.AuditLogVO;
import com.example.news.entity.AuditLog;
import com.example.news.mapper.AuditLogMapper;
import com.example.news.service.impl.AuditLogServiceImpl;
import com.example.news.testutil.TestDataBuilder;
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.*;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@DisplayName("AuditLogService 单元测试")
class AuditLogServiceImplTest {

    @Mock AuditLogMapper auditLogMapper;
    @InjectMocks AuditLogServiceImpl auditLogService;

    @Test
    @DisplayName("正常分页查询")
    void shouldReturnPagedAuditLogs() {
        var log = TestDataBuilder.createAuditLog(1L, 1L, "admin", "新闻管理", "CREATE");
        var page = new Page<AuditLog>(1, 10, 1);
        page.setRecords(List.of(log));

        when(auditLogMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class))).thenReturn(page);

        Page<AuditLogVO> result = auditLogService.listAuditLogs(1, 10, null, null);

        assertThat(result.getRecords()).hasSize(1);
        assertThat(result.getRecords().get(0).getUsername()).isEqualTo("admin");
    }

    @Test
    @DisplayName("按模块筛选")
    void shouldFilterByModule() {
        when(auditLogMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class)))
                .thenReturn(new Page<>(1, 10, 0));

        Page<AuditLogVO> result = auditLogService.listAuditLogs(1, 10, "用户管理", null);

        assertThat(result.getRecords()).isEmpty();
    }

    @Test
    @DisplayName("按用户名筛选")
    void shouldFilterByUsername() {
        when(auditLogMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class)))
                .thenReturn(new Page<>(1, 10, 0));

        Page<AuditLogVO> result = auditLogService.listAuditLogs(1, 10, null, "admin");

        assertThat(result.getRecords()).isEmpty();
    }

    @Test
    @DisplayName("同时按模块和用户名筛选")
    void shouldFilterByBothModuleAndUsername() {
        when(auditLogMapper.selectPage(any(Page.class), any(LambdaQueryWrapper.class)))
                .thenReturn(new Page<>(1, 10, 0));

        Page<AuditLogVO> result = auditLogService.listAuditLogs(1, 10, "新闻管理", "admin");

        assertThat(result.getRecords()).isEmpty();
    }
}
