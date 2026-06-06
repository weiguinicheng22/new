package com.example.news.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.example.news.entity.News;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

@Mapper
public interface NewsMapper extends BaseMapper<News> {

    @Select("SELECT t.name, COUNT(n.id) AS cnt FROM tb_category t " +
            "LEFT JOIN tb_news n ON t.id = n.category_id AND n.deleted = 0 " +
            "WHERE t.deleted = 0 GROUP BY t.id, t.name")
    List<Map<String, Object>> getCategoryDistribution();

    @Select("SELECT DATE(create_time) AS d, COUNT(*) AS cnt " +
            "FROM tb_news WHERE deleted = 0 " +
            "AND create_time >= #{start} " +
            "GROUP BY DATE(create_time) ORDER BY d")
    List<Map<String, Object>> getDailyTrend(@Param("start") LocalDateTime start);

    @Select("SELECT COUNT(*) FROM tb_news WHERE deleted = 0 AND create_time >= #{start}")
    long countTodayNews(@Param("start") LocalDateTime start);
}
