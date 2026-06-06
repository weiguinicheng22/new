package com.example.news.unit;

import com.example.news.entity.Category;
import com.example.news.mapper.CategoryMapper;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.jdbc.AutoConfigureTestDatabase;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

import static org.assertj.core.api.Assertions.*;

@SpringBootTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
@ActiveProfiles("test")
@Transactional
@DisplayName("CategoryMapper H2 集成测试")
class CategoryMapperTest {

    @Autowired CategoryMapper categoryMapper;

    @Test
    @DisplayName("插入分类并查询")
    void shouldInsertAndSelect() {
        Category c = new Category();
        c.setName("Tech");
        c.setParentId(0L);
        c.setSortOrder(0);
        c.setStatus(1);
        categoryMapper.insert(c);

        Category found = categoryMapper.selectById(c.getId());
        assertThat(found).isNotNull();
        assertThat(found.getName()).isEqualTo("Tech");
    }

    @Test
    @DisplayName("父子分类结构")
    void shouldSupportParentChild() {
        Category parent = new Category();
        parent.setName("Parent");
        parent.setParentId(0L);
        parent.setSortOrder(0);
        parent.setStatus(1);
        categoryMapper.insert(parent);

        Category child = new Category();
        child.setName("Child");
        child.setParentId(parent.getId());
        child.setSortOrder(1);
        child.setStatus(1);
        categoryMapper.insert(child);

        List<Category> children = categoryMapper.selectList(
                new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<Category>()
                        .eq(Category::getParentId, parent.getId())
        );
        assertThat(children).hasSize(1);
        assertThat(children.get(0).getName()).isEqualTo("Child");
    }

    @Test
    @DisplayName("按状态筛选")
    void shouldFilterByStatus() {
        Category active = new Category();
        active.setName("Active");
        active.setStatus(1);
        active.setParentId(0L);
        categoryMapper.insert(active);

        Category disabled = new Category();
        disabled.setName("Disabled");
        disabled.setStatus(0);
        disabled.setParentId(0L);
        categoryMapper.insert(disabled);

        var wrapper = new com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper<Category>()
                .eq(Category::getStatus, 0);
        List<Category> result = categoryMapper.selectList(wrapper);
        assertThat(result).hasSize(1);
    }

    @Test
    @DisplayName("countNewsByCategory 自定义方法")
    void shouldCountNewsByCategory() {
        Category c = new Category();
        c.setName("Empty");
        c.setStatus(1);
        c.setParentId(0L);
        categoryMapper.insert(c);

        long count = categoryMapper.countNewsByCategory(c.getId());
        assertThat(count).isEqualTo(0L);
    }
}
