package com.example.news.service.impl;

import com.example.news.dto.PermissionVO;
import com.example.news.entity.Permission;
import com.example.news.mapper.PermissionMapper;
import com.example.news.service.PermissionService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class PermissionServiceImpl implements PermissionService {

    private final PermissionMapper permissionMapper;

    @Override
    public List<PermissionVO> getPermissionTree() {
        List<Permission> all = permissionMapper.selectList(null);
        List<PermissionVO> vos = all.stream().map(this::toVO).toList();

        Map<Long, List<PermissionVO>> childrenMap = vos.stream()
                .filter(v -> v.getParentId() != null && v.getParentId() != 0)
                .collect(Collectors.groupingBy(PermissionVO::getParentId));

        List<PermissionVO> roots = new ArrayList<>();
        for (PermissionVO vo : vos) {
            if (vo.getParentId() == null || vo.getParentId() == 0) {
                vo.setChildren(childrenMap.getOrDefault(vo.getId(), List.of()));
                roots.add(vo);
            }
        }
        return roots;
    }

    @Override
    public List<PermissionVO> getPermissionsByRoleId(Long roleId) {
        List<Permission> permissions = permissionMapper.selectPermissionsByRoleId(roleId);
        return permissions.stream().map(p -> {
            PermissionVO vo = new PermissionVO();
            vo.setId(p.getId());
            vo.setPermName(p.getPermName());
            vo.setPermCode(p.getPermCode());
            vo.setPermType(p.getPermType());
            vo.setParentId(p.getParentId());
            vo.setSortOrder(p.getSortOrder());
            return vo;
        }).toList();
    }

    private PermissionVO toVO(Permission p) {
        PermissionVO vo = new PermissionVO();
        vo.setId(p.getId());
        vo.setPermName(p.getPermName());
        vo.setPermCode(p.getPermCode());
        vo.setPermType(p.getPermType());
        vo.setParentId(p.getParentId());
        vo.setPath(p.getPath());
        vo.setSortOrder(p.getSortOrder());
        vo.setCreateTime(p.getCreateTime());
        return vo;
    }
}
