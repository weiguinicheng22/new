package com.example.news.controller;

import com.example.news.common.Result;
import com.example.news.dto.DashboardStatsVO;
import com.example.news.service.DashboardService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "仪表盘", description = "统计数据、趋势、分类占比")
@RestController
@RequestMapping("/api/dashboard")
@RequiredArgsConstructor
public class DashboardController {

    private final DashboardService dashboardService;

    @Operation(summary = "仪表盘总览")
    @GetMapping("/stats")
    @PreAuthorize("isAuthenticated()")
    public Result<DashboardStatsVO> stats() {
        return Result.success(dashboardService.getDashboardStats());
    }
}
