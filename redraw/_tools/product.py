"""Product models (images/product): flat step diagrams redrawn with the Christmas pipeline (xmas.body),
the final photo redrawn as a flat illustration (threed.body3).  All steps upright.

Step analysis (prompt section 1), one line per step, also used as the caption on the comparison page.
"""
import os
import xmas, threed, collage
import kirigami as K

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'images', 'product')

DESC = {
    'car': {
        1: "Giấy vuông 210×210 mm, mặt trắng lên (mặt kia xanh nhạt). Gấp đôi theo đường dọc và ngang rồi mở ra.",
        2: "Gấp mép trên và mép dưới vào đường giữa theo 2 đường chấm (gấp thung lũng), mũi tên vào giữa.",
        3: "Dải xanh 2 lớp: gấp đôi hai nửa vào đường giữa rồi mở ra; được dải trắng 4 phần, gấp mép trên ra sau.",
        4: "Dải dài: gấp lật vào trong 2 góc trên (mũi tên khối) tạo nóc xe, và 2 góc dưới tạo bánh xe.",
        5: "Gấp lật vào trong các góc nhỏ ở đầu và đuôi xe (mũi tên khối) cho xe gọn lại.",
        6: "Vẽ cửa sổ, cửa xe, đèn trước và đèn hậu.",
        7: "Hoàn thành chiếc ô tô.",
    },
    'van': {
        1: "Chuẩn bị giấy vàng 100×100 mm và 2 giấy xám 25×25 mm làm bánh xe.",
        2: "Giấy vàng: gấp đôi theo đường ngang, nửa trên xuống dưới (gấp thung lũng).",
        3: "Cắt một đường từ mép trên xuống giữa; gấp lật vào trong góc trên trái (đầu xe) và gấp phần phải xuống (thùng xe).",
        4: "Được thân xe tải. Giấy xám: gấp 4 góc ra sau theo đường chấm để thành hình bát giác.",
        5: "Dán 2 bánh xe xám vào thân xe.",
        6: "Vẽ cửa kính và vành bánh xe.",
        7: "Hoàn thành xe tải.",
    },
    'whale': {
        1: "Giấy vuông xoay hình thoi, mặt xanh nhạt lên: gấp đôi theo đường chéo ngang rồi mở ra.",
        2: "Gấp hai cạnh bên phải vào đường giữa theo 2 đường nét đứt (thung lũng), mũi tên vào giữa.",
        3: "Hình diều: gấp góc trái sang phải theo đường nét đứt dọc.",
        4: "Gấp đôi theo đường giữa, nửa dưới lên trên (mũi tên đi ra sau).",
        5: "Gấp lật vào trong đầu nhọn bên phải lên trên theo đường nét đứt để làm đuôi.",
        6: "Vẽ mắt, má hồng và miệng.",
        7: "Hoàn thành cá voi.",
    },
    'convertible': {
        1: "Giấy vuông 210×210 mm, mặt trắng lên (mặt kia xanh lá). Gấp đôi theo đường dọc và ngang rồi mở ra.",
        2: "Gấp mép dưới lên tới nếp giữa theo đường chấm (gấp thung lũng).",
        3: "Dải xanh ở dưới: gấp 2 góc dưới ra sau theo 2 đường chéo chấm (mũi tên xuống) làm bánh xe.",
        4: "Gấp nửa trên xuống theo đường chấm ngang, mũi tên đi ra sau.",
        5: "Mặt xanh: gấp chéo góc trên phải xuống theo đường chấm; gấp các góc nhỏ hai bên vào trong.",
        6: "Gấp các góc nhỏ ở mũi xe và đuôi xe vào trong, nâng kính chắn gió lên.",
        7: "Vẽ cửa xe, đèn và cửa kính.",
        8: "Hoàn thành ô tô mui trần.",
    },
    'knife': {
        1: "Giấy A4 (210×297 mm), một màu: gấp đôi theo đường dọc rồi mở ra.",
        2: "Gấp hai mép vào nếp giữa; gấp hai góc trên vào đường giữa theo đường chấm.",
        3: "Gấp mép trái vào theo đường chấm; gấp tiếp sang phải để dải hẹp lại.",
        4: "Gấp đôi dải theo chiều dọc; gấp xéo đầu trên thành mũi dao.",
        5: "Gấp lật vào trong ở giữa dải theo đường chấm để tạo chuôi dao.",
        6: "Gấp mép chuôi vào trong theo mũi tên cho chuôi dày và gọn.",
        7: "Được con dao: lưỡi dài, chuôi gập xiên.",
        8: "Hoàn thành con dao giấy.",
    },
    'ninja_face': {
        1: "Giấy vuông, mặt trắng lên (mặt kia tím than): gấp đôi theo đường dọc và ngang rồi mở ra.",
        2: "Gấp mép dưới lên theo đường nét đứt (thung lũng) để lộ dải tím than.",
        3: "Gấp mép trên xuống theo nét đứt ở vạch 1/3, chia phần trắng làm 3.",
        4: "Được dải trắng ở giữa. Gấp hai mép bên ra sau theo 2 đường nét đứt dọc (mũi tên vòng ra sau).",
        5: "Gấp 2 góc trên ra sau theo đường chéo nét đứt (mũi tên vòng).",
        6: "Gấp 2 góc dưới ra sau theo đường chéo nét đứt.",
        7: "Mặt ninja hình bát giác: vẽ mắt lên dải trắng.",
        8: "Hoàn thành mặt ninja.",
    },
    'popper': {
        1: "Giấy A4 (210×297 mm), mặt trắng lên (mặt kia xám): gấp đôi theo đường dọc rồi mở ra.",
        2: "Gấp đôi theo đường ngang (dưới lên trên) rồi mở ra.",
        3: "Gấp 4 góc vào đường giữa theo 4 đường chéo chấm, góc tới vòng tròn.",
        4: "Hình lục giác: gấp đôi theo đường ngang, nửa trên xuống nửa dưới.",
        5: "Gấp hai góc trên xuống chạm vòng tròn ở đáy rồi mở ra (mũi tên hai chiều).",
        6: "Gấp lật vào trong hai góc trên (mũi tên khối) → hình vuông; gấp đôi theo đường chéo sang phải.",
        7: "Được tam giác nhiều lớp, túi giấy ở dưới.",
        8: "Cầm góc nhọn và vung mạnh xuống: giấy bật ra kêu “BAHH!”.",
    },
    'rabbit': {
        1: "Giấy vuông xoay hình thoi, mặt xám nhạt lên: gấp đôi theo đường chéo ngang rồi mở ra.",
        2: "Gấp hai cạnh bên trái vào đường giữa theo 2 đường nét đứt (thung lũng).",
        3: "Hình diều: gấp góc phải sang trái theo đường nét đứt dọc.",
        4: "Gấp phần mũi trở lại sang phải theo đường nét đứt dọc (xếp ly).",
        5: "Gấp đôi theo đường giữa, nửa trên xuống nửa dưới.",
        6: "Cắt theo đường hồng ở đầu nhọn để tách hai tai, gấp một tai lên theo đường nét đứt.",
        7: "Vẽ mắt, má và mũi cho thỏ.",
        8: "Hoàn thành chú thỏ.",
    },
    'scattergun': {
        1: "Giấy A3 (297×420 mm), mặt trắng lên (mặt kia vàng): gấp đôi theo đường dọc.",
        2: "Gấp đôi tiếp 2 lần theo đường chấm dọc → dải vàng hẹp (báng súng).",
        3: "Tờ A3 trắng thứ hai: cuộn chặt từ trái sang phải theo mũi tên xoắn.",
        4: "Gấp đôi ống giấy ở giữa (đường chấm) → hai nòng song song.",
        5: "Quấn dải vàng quanh hai nòng theo mũi tên.",
        6: "Gấp đầu dải vàng xuống theo đường chấm để làm báng.",
        7: "Được khẩu súng hai nòng.",
        8: "Hoàn thành súng săn.",
    },
    'stealth_fighter_jet': {
        1: "Giấy vuông 100×100 mm màu hồng: gấp đôi theo 2 đường chéo rồi mở ra.",
        2: "Gấp đôi theo đường chéo, góc dưới phải lên góc trên trái.",
        3: "Gấp tam giác đôi lại theo đường chấm → được hình vuông nhỏ nhiều lớp.",
        4: "Mở túi và ép dẹt theo mũi tên, gấp vạt xuống chéo theo đường chấm.",
        5: "Gấp xếp ly hai vạt nhỏ theo đường chấm (mũi tên ziczac lên).",
        6: "Gấp cánh ra hai bên, dựng thân máy bay theo mũi tên.",
        7: "Vẽ cửa sổ buồng lái và các ô cửa.",
        8: "Hoàn thành máy bay chiến đấu tàng hình.",
    },
}
DESC.update({
    'banana': {
        1: "Giấy vuông xoay hình thoi, mặt vàng nhạt lên: gấp đôi theo đường chéo ngang, nửa trên xuống (gấp thung lũng).",
        2: "Tam giác vàng: gấp góc dưới lên vượt quá cạnh trên theo đường nét đứt ngang.",
        3: "Gấp đầu nhọn nhỏ ra sau theo đường nét đứt (mũi tên vòng ra sau).",
        4: "Gấp đôi theo đường nét đứt dọc, nửa phải sang trái.",
        5: "Phóng to: gấp vạt trên chéo xuống phải theo đường nét đứt.",
        6: "Gấp vạt tiếp theo chéo xuống theo đường nét đứt.",
        7: "Gấp góc trái ra sau theo đường nét đứt (mũi tên vòng) cho tròn đầu.",
        8: "Được nải chuối 3 quả xếp chồng.",
        9: "Hoàn thành nải chuối.",
    },
    'cat': {
        1: "Giấy vuông xoay hình thoi, mặt cam nhạt lên: gấp đôi theo đường chéo ngang, nửa trên xuống.",
        2: "Tam giác cam: gấp đôi theo đường dọc rồi mở ra (mũi tên hai chiều).",
        3: "Gấp hai góc dưới lên theo 2 đường nét đứt chéo để làm tai.",
        4: "Gấp mũi trên xuống theo nét đứt; gấp hai góc bên và mũi dưới vào theo nét đứt.",
        5: "Được đầu mèo. Lật mặt sau.",
        6: "Mặt trước đầu mèo: dùng bút vẽ mặt.",
        7: "Vẽ (hoặc dán bằng hồ) mắt, má, mũi và miệng.",
        8: "Vẽ thêm ria mèo.",
        9: "Hoàn thành mặt mèo.",
    },
    'claws': {
        1: "Giấy A4 (210×297 mm), mặt trắng lên (mặt kia xanh): gấp góc dưới phải lên mép trái theo đường chéo chấm.",
        2: "Gấp phần chữ nhật trên xuống theo đường chấm ngang, góc tới vòng tròn.",
        3: "Gấp vạt trắng sang trái theo đường chấm; được hình vuông, gấp chéo góc trên phải xuống.",
        4: "Tam giác xanh nhiều lớp: gấp góc phải lên chạm góc trên theo đường chấm.",
        5: "Gấp mép dưới lên theo đường chấm xiên (mũi tên lên).",
        6: "Gấp đôi tam giác theo đường chéo, góc trên xuống dưới.",
        7: "Được móng vuốt: cuộn tròn và nhét góc vào túi (phóng to trong vòng tròn).",
        8: "Ấn ngón tay vào túi ở đáy móng (mũi tên khối).",
        9: "Làm 4 móng và đeo vào các ngón tay: hoàn thành móng vuốt.",
    },
    'duck': {
        1: "Giấy vuông xoay hình thoi, mặt trắng lên: gấp hai cạnh dưới vào đường giữa theo nét đứt (mũi tên vào giữa).",
        2: "Hình diều xanh xám: gấp tiếp hai cạnh vào đường giữa theo nét đứt.",
        3: "Được hình diều hẹp.",
        4: "Gấp đôi theo đường giữa ra sau (mũi tên vòng ra sau).",
        5: "Gấp đầu nhọn xuống theo đường nét đứt xiên (mũi tên).",
        6: "Gấp lật đầu nhọn lần nữa theo nét đứt để làm đầu và mỏ.",
        7: "Được thiên nga có cổ dài và mỏ.",
        8: "Vẽ mắt.",
        9: "Hoàn thành con vịt (thiên nga) giấy.",
    },
    'eggplant': {
        1: "Giấy vuông xoay hình thoi, mặt tím lên: gấp đôi theo đường chéo dọc rồi mở ra.",
        2: "Gấp góc trên xuống theo đường nét đứt ngang (mũi tên xuống).",
        3: "Lật mặt sau (mũi tên vòng).",
        4: "Mặt tím nhạt: gấp hai cạnh vào đường giữa theo 2 đường nét đứt xiên.",
        5: "Gấp đôi theo đường giữa, nửa phải sang trái.",
        6: "Gấp góc dưới ra sau theo đường nét đứt (mũi tên vòng ra sau).",
        7: "Được quả cà tím; dùng bút tô cuống.",
        8: "Tô cuống màu xanh lá.",
        9: "Hoàn thành quả cà tím.",
    },
})

DESC.update({
    'envelope_simple': {
        1: "Giấy vuông xoay hình thoi, mặt nhạt lên: gấp đôi theo 2 đường chéo rồi mở ra.",
        2: "Gấp hai góc trái và phải vào theo 2 đường nét đứt dọc rồi mở ra (mũi tên vào trong).",
        3: "Gấp hai góc bên vào theo nếp; gấp góc dưới lên chạm chấm giữa theo đường nét đứt ngang.",
        4: "Gấp hai cạnh dưới vào theo 2 đường nét đứt chéo (mũi tên vào giữa).",
        5: "Dán keo vào hai mép dưới (vạch đậm).",
        6: "Gấp phần dưới lên theo đường nét đứt ngang (mũi tên lên).",
        7: "Gấp nắp trên xuống theo đường nét đứt ngang.",
        8: "Được phong bì.",
        9: "Hoàn thành phong bì.",
    },
    'grass': {
        1: "Giấy vuông xoay hình thoi, mặt xanh nhạt lên: gấp đôi theo đường chéo ngang, góc dưới lên trên.",
        2: "Tam giác xanh: gấp đôi theo đường nét đứt dọc, nửa phải sang trái.",
        3: "Xoay hình 90° theo mũi tên.",
        4: "Gấp vạt trên lên theo đường nét đứt xiên (mũi tên lên).",
        5: "Gấp vạt tiếp theo lên theo đường nét đứt xiên.",
        6: "Gấp góc phải ra sau theo đường nét đứt (mũi tên vòng ra sau).",
        7: "Gấp góc dưới phải ra sau theo đường nét đứt.",
        8: "Được khóm cỏ 3 lá.",
        9: "Hoàn thành khóm cỏ.",
    },
    'pencil': {
        1: "Giấy vuông, mặt màu da lên (mặt kia cam): gấp đôi theo đường dọc và ngang rồi mở ra.",
        2: "Gấp mép trên xuống theo đường nét đứt ngang để lộ dải cam.",
        3: "Gấp hai góc trên vào theo 2 đường nét đứt chéo.",
        4: "Gấp hai bên ra sau theo 2 đường nét đứt dọc (mũi tên vòng ra sau).",
        5: "Gấp phần dưới ra sau ở vạch 1/3 theo đường nét đứt ngang.",
        6: "Gấp hai góc dưới ra sau theo 2 đường nét đứt chéo.",
        7: "Gấp hai góc nhỏ của tóc vào theo đường nét đứt; dùng bút vẽ mặt.",
        8: "Vẽ mắt, lông mày, má và miệng.",
        9: "Hoàn thành mặt cậu bé.",
    },
    'penguin': {
        1: "Giấy vuông xoay hình thoi, mặt tím lên: gấp đôi theo 2 đường chéo rồi mở ra.",
        2: "Gấp góc dưới lên vượt qua tâm theo mũi tên, đánh dấu chiều rộng bằng nét đứt.",
        3: "Gấp mũi nhỏ ở giữa xuống theo đường nét đứt.",
        4: "Phóng to: hai nếp dọc gấp rồi mở ra theo mũi tên hai chiều.",
        5: "Gấp hai bên vào theo 2 đường nét đứt dọc (mũi tên vào giữa).",
        6: "Gấp hai cánh ra ngoài theo mũi tên; đánh dấu chiều rộng mỏ.",
        7: "Gấp chóp trên xuống làm mỏ.",
        8: "Dán mắt cho chim cánh cụt.",
        9: "Hoàn thành chim cánh cụt.",
    },
    'plane': {
        1: "Giấy chữ nhật, hai góc trên đã gấp: gấp đôi theo đường nét đứt dọc rồi mở ra.",
        2: "Gấp nửa trái sang phải theo đường nét đứt dọc.",
        3: "Gấp góc trên ra sau theo mũi tên vòng.",
        4: "Gấp nửa phải sang trái theo đường nét đứt dọc.",
        5: "Gấp vạt trên xuống bên trái theo mũi tên.",
        6: "Gấp cánh trái lên theo mũi tên; gấp cánh phải lên.",
        7: "Gấp cánh còn lại lên tương tự.",
        8: "Được máy bay giấy.",
        9: "Hoàn thành máy bay giấy.",
    },
})

DESC.update({
    'taxi': {
        1: "Giấy vuông, mặt vàng nhạt lên (mặt kia vàng cam): gấp đôi theo đường dọc và ngang rồi mở ra.",
        2: "Gấp mép dưới lên theo đường nét đứt ngang.",
        3: "Dải vàng cam ở dưới: gấp hai góc dưới xuống theo 2 đường nét đứt chéo (mũi tên xuống).",
        4: "Được hai bánh xe ở dưới. Lật mặt sau.",
        5: "Mặt vàng cam: gấp mép trên xuống theo đường nét đứt ngang.",
        6: "Gấp hai góc trên ra sau theo 2 đường nét đứt chéo (mũi tên vòng ra sau).",
        7: "Được thân taxi; dùng bút vẽ chi tiết.",
        8: "Vẽ (hoặc dán) cửa kính xanh và đèn xe.",
        9: "Hoàn thành xe taxi.",
    },
    'tree': {
        1: "Giấy vuông xoay hình thoi, mặt xanh nhạt lên: gấp đôi theo đường chéo dọc rồi mở ra.",
        2: "Gấp hai cạnh trên vào đường giữa theo 2 đường nét đứt (mũi tên vào giữa).",
        3: "Hình diều xanh: gấp chóp trên xuống theo đường nét đứt ngang.",
        4: "Gấp mũi dưới lên theo đường nét đứt ngang.",
        5: "Lật mặt sau (mũi tên vòng).",
        6: "Gấp các góc trên và dưới ra sau theo đường nét đứt (mũi tên vòng ra sau) để bo tròn tán.",
        7: "Dán thân cây màu nâu vào tán bằng keo.",
        8: "Được cây xanh có thân nâu.",
        9: "Hoàn thành cây xanh.",
    },
    'truck': {
        1: "Giấy vuông, mặt cam nhạt lên (mặt kia cam): gấp đôi theo đường dọc và ngang rồi mở ra.",
        2: "Gấp mép dưới lên ở vạch 1/3 theo đường nét đứt ngang.",
        3: "Dải cam ở dưới: gấp hai góc dưới xuống theo 2 đường nét đứt chéo (mũi tên xuống).",
        4: "Được hai bánh xe ở dưới. Lật mặt sau.",
        5: "Mặt cam: gấp mép trên xuống ở vạch 1/3 theo đường nét đứt.",
        6: "Gấp góc trên phải theo đường nét đứt chéo (mũi tên lên) để làm đầu xe.",
        7: "Gấp góc đầu xe xuống theo đường nét đứt; dùng bút vẽ chi tiết.",
        8: "Vẽ cửa kính xanh, tay nắm và bánh xe đen.",
        9: "Hoàn thành xe tải.",
    },
    'tulip': {
        1: "Phần 1 (hoa): giấy vuông xoay hình thoi, mặt hồng nhạt lên: gấp đôi theo đường chéo ngang.",
        2: "Tam giác đỏ: gấp hai góc lên theo 2 đường nét đứt xiên (mũi tên hai chiều).",
        3: "Gấp mũi dưới ra sau theo đường nét đứt ngang (mũi tên vòng).",
        4: "Phần 2 (thân): giấy xanh xoay hình thoi: gấp hai cạnh vào đường giữa theo nét đứt.",
        5: "Gấp đôi theo đường giữa, nửa trái sang phải.",
        6: "Gấp phần dưới lên theo đường nét đứt ngang (mũi tên) làm lá.",
        7: "Dán bông hoa vào thân bằng keo.",
        8: "Được bông tulip có thân xanh.",
        9: "Hoàn thành hoa tulip.",
    },
    'yacht': {
        1: "Giấy vuông, mặt xanh nhạt lên: gấp đôi theo đường dọc và ngang rồi mở ra.",
        2: "Gấp 4 góc vào tâm theo 4 đường nét đứt (mũi tên vào chấm giữa).",
        3: "Hình vuông xanh đậm xoay hình thoi. Lật mặt sau và xoay (mũi tên).",
        4: "Gấp hai mép bên ra ngoài theo 2 đường nét đứt dọc.",
        5: "Gấp đôi theo đường chéo, góc dưới trái lên góc trên phải.",
        6: "Gấp vạt lên theo đường nét đứt chéo (mũi tên lên trái).",
        7: "Gấp góc dưới ra sau theo đường nét đứt (mũi tên vòng ra sau).",
        8: "Được chiếc thuyền có buồm.",
        9: "Hoàn thành du thuyền.",
    },
})

DESC.update({
    'axe': {
        1: "Chuẩn bị 2 tờ giấy A4 (210×297 mm), đánh số tờ 1 và tờ 2.",
        2: "Tờ 1: cuộn chặt theo chiều dọc thành ống tròn (mũi tên xoắn), bôi keo mép giấy để giữ ống làm cán rìu.",
        3: "Tờ 2: gấp đôi theo đường nét đứt ngang, mép dưới lên mép trên (mũi tên).",
        4: "Gấp đôi theo đường dọc rồi mở ra; gấp hai góc trên xuống chạm điểm giữa mép dưới (vòng tròn).",
        5: "Gấp hai góc dưới vào điểm giữa theo đường nét đứt (vòng tròn); được hình mũi nhọn, gấp vạt dưới lên (mũi tên).",
        6: "Được lưỡi rìu tam giác dài; gấp phần đáy vào trong theo đường nét đứt (mũi tên).",
        7: "Dùng kéo rạch một khe dọc trên ống giấy (vạch đỏ).",
        8: "Luồn lưỡi rìu qua khe trên ống (mũi tên).",
        9: "Được lưỡi rìu gắn vào cán.",
        10: "Hoàn thành chiếc rìu giấy.",
    },
    'elephant': {
        1: "Giấy vuông xoay hình thoi, mặt xám nhạt lên: gấp đôi theo hai đường chéo rồi mở ra.",
        2: "Gấp góc trên xuống tâm rồi gấp ngược lên ở vạch 1/2 (đường nét đứt).",
        3: "Gấp hai cạnh dưới vào đường giữa theo 2 đường nét đứt chéo (mũi tên vào giữa).",
        4: "Hình tam giác dài xám đậm: gấp vạt trái ra ngoài theo đường nét đứt chéo (mũi tên).",
        5: "Gấp vạt phải ra ngoài tương tự để làm tai.",
        6: "Gấp vòi lên theo đường nét đứt ngang (mũi tên lên).",
        7: "Phóng to: gấp vòi xuống lại theo đường nét đứt ngang để tạo nếp gấp bậc thang.",
        8: "Gấp hai góc trên ra sau theo đường nét đứt (mũi tên), rồi lật mặt sau (mũi tên vòng).",
        9: "Vẽ hoặc dán mắt đen và má hồng.",
        10: "Hoàn thành chú voi.",
    },
    'karambit': {
        1: "Giấy vuông xoay hình thoi, mặt vàng nhạt lên: gấp đôi theo hai đường chéo rồi mở ra.",
        2: "Gấp hai góc trái, phải vào theo 2 đường nét đứt dọc (mũi tên vào giữa).",
        3: "Gấp tiếp hai mép vào đường giữa theo 2 đường nét đứt.",
        4: "Gấp đôi theo đường dọc (mũi tên ra sau); được thanh dài, gấp nếp ngang ở giữa (mũi tên).",
        5: "Gấp vạt dưới theo đường nét đứt ngang (mũi tên xuống), rồi gài ra sau (mũi tên).",
        6: "Thanh nằm ngang: gấp đầu phải vào trong (mũi tên), được thanh có hai mũi vát.",
        7: "Gấp gập thanh theo đường nét đứt chéo để tạo góc (mũi tên).",
        8: "Gấp các đoạn còn lại theo đường nét đứt (mũi tên) để tạo lưỡi cong.",
        9: "Cuộn đầu phải thành vòng tròn đeo ngón tay (vòng nét đứt).",
        10: "Hoàn thành dao karambit.",
    },
    'modular_shuriken': {
        1: "Giấy vuông cam xoay hình thoi, đã có nếp gấp chéo; hai tay giữ hai góc trái, phải.",
        2: "Ấn hai góc bên vào trong theo các nếp để gấp xẹp.",
        3: "Được hình vuông nhỏ có các nếp chéo.",
        4: "Ấn hai cạnh vào theo nếp để tạo hình thoi đứng.",
        5: "Gấp góc dưới lên, được hình mũi tên.",
        6: "Gấp đôi, được mô-đun hình bình hành.",
        7: "Gài các mép của mô-đun vào nhau.",
        8: "Làm thêm nhiều mô-đun (cam và xanh) rồi lồng chúng vào nhau.",
        9: "Lắp xen kẽ mô-đun cam và xanh thành vòng tròn.",
        10: "Hoàn thành phi tiêu ghép mô-đun.",
    },
    'jet': {
        1: "Giấy A4 (mặt tím, mặt sau trắng): gấp đôi theo đường dọc rồi mở ra (mũi tên).",
        2: "Cắt đôi theo nếp giữa bằng kéo, được 2 dải dài.",
        3: "Gấp đôi dải theo đường dọc rồi mở; gấp chéo các góc ở hai đầu tới vòng tròn đánh dấu rồi mở ra.",
        4: "Gấp chéo các góc theo hướng còn lại rồi mở ra; được nếp chữ X ở hai đầu.",
        5: "Gấp xẹp hai đầu thành tam giác theo các nếp (vòng tròn), được hình hai đầu mũi tên.",
        6: "Gấp hai vạt đầu trên vào giữa (mũi tên); hình phóng to cho thấy chi tiết mũi máy bay.",
        7: "Gấp đầu dưới lên theo đường giữa tới vòng tròn (mũi tên đỏ).",
        8: "Ấn hai bên vào (mũi tên đỏ đậm) để bung cánh, rồi gấp nếp zigzag ở thân (mũi tên).",
        9: "Kéo hai cánh sang hai bên (mũi tên).",
        10: "Được máy bay phản lực.",
        11: "Hoàn thành máy bay phản lực.",
    },
    'sunflower': {
        1: "Phần 1 (bông): giấy vuông vàng nhạt, gấp 4 góc vào tâm theo 4 đường nét đứt (mũi tên).",
        2: "Gấp 4 góc ra ngoài theo 4 đường nét đứt (mũi tên ra).",
        3: "Được bông hoa có 8 cánh; lật mặt sau (mũi tên vòng).",
        4: "Được bông hoa vàng hình ngôi sao 8 cánh.",
        5: "Phần 2 (thân): giấy vuông xanh nhạt, gấp đôi theo đường chéo rồi mở ra (mũi tên).",
        6: "Gấp hai cạnh vào đường chéo theo 2 đường nét đứt (mũi tên vào giữa).",
        7: "Gấp góc trên phải xuống theo đường nét đứt (mũi tên).",
        8: "Gấp đôi theo đường nét đứt ngang (mũi tên), rồi lật mặt sau (mũi tên vòng).",
        9: "Dán bông hoa lên thân (mũi tên), dùng bút để vẽ.",
        10: "Vẽ lưới nâu ở nhụy hoa.",
        11: "Hoàn thành hoa hướng dương.",
    },
    'tank': {
        1: "Chuẩn bị giấy A4 (210×297 mm) và giấy vuông 50×50 mm; gấp đôi tờ A4 theo đường dọc rồi mở (mũi tên).",
        2: "Gấp đôi dải rồi mở; gấp chéo các góc ở hai đầu tới vòng tròn đánh dấu rồi mở ra.",
        3: "Gấp chéo các góc theo hướng còn lại rồi mở ra; được nếp chữ X ở hai đầu.",
        4: "Gấp xẹp hai đầu thành tam giác theo các nếp (vòng tròn), được hình hai đầu mũi tên.",
        5: "Gấp hai cạnh vào giữa (mũi tên), rồi gấp vạt ở đầu trên.",
        6: "Gấp đầu dưới lên và lồng vào nhau (mũi tên) để dựng thân xe tăng.",
        7: "Được thân và tháp pháo xe tăng.",
        8: "Giấy 50×50 mm: cuộn chặt thành ống (mũi tên xoắn) làm nòng pháo.",
        9: "Cắm nòng pháo vào tháp pháo (mũi tên).",
        10: "Được xe tăng hoàn chỉnh.",
        11: "Hoàn thành xe tăng.",
    },
    'darts': {
        1: "Hai tờ giấy 210×210 mm (xanh và trắng): gấp đôi theo đường dọc rồi mở ra (mũi tên).",
        2: "Gấp hai mép vào nếp giữa theo 2 đường nét đứt (mũi tên vào giữa).",
        3: "Gấp đôi theo đường dọc (mũi tên), làm giống nhau cho cả hai tờ.",
        4: "Gấp đôi theo đường ngang rồi mở ra (mũi tên).",
        5: "Gấp chéo hai đầu theo đường nét đứt; hai tờ gấp ngược chiều nhau.",
        6: "Gấp chéo hai đầu thêm lần nữa (mũi tên), được hai mảnh hình chữ Z.",
        7: "Lật mặt (mũi tên vòng) rồi đặt mảnh xanh chồng chéo lên mảnh trắng (mũi tên).",
        8: "Gấp hai mũi xanh vào túi của mảnh trắng (mũi tên).",
        9: "Lật mặt sau (mũi tên vòng).",
        10: "Gấp hai mũi trắng vào túi của mảnh xanh (mũi tên).",
        11: "Được phi tiêu 4 cánh xanh – trắng.",
        12: "Hoàn thành phi tiêu.",
    },
    'lamp': {
        1: "Phần 1 (chụp đèn): giấy vuông cam, gấp đôi theo đường dọc và ngang rồi mở ra.",
        2: "Gấp hai mép vào nếp giữa theo 2 đường nét đứt dọc (mũi tên).",
        3: "Gấp hai góc dưới ra ngoài theo 2 đường nét đứt chéo (mũi tên).",
        4: "Gấp phần trên ra sau theo đường nét đứt ngang (mũi tên vòng).",
        5: "Gấp hai góc trên ra sau theo 2 đường nét đứt (mũi tên), được chụp đèn.",
        6: "Phần 2 (thân đèn): giấy cam, cắt đôi theo đường nét đứt dọc (kéo).",
        7: "Lấy nửa tờ: gấp đôi theo đường dọc rồi mở ra (mũi tên).",
        8: "Gấp hai mép vào nếp giữa theo 2 đường nét đứt (mũi tên).",
        9: "Gấp hai góc dưới ra ngoài theo đường nét đứt chéo, được thân đèn có đế.",
        10: "Dán chụp đèn lên thân (mũi tên), dùng bút và keo.",
        11: "Vẽ đường lượn sóng trang trí và dây công tắc.",
        12: "Hoàn thành đèn ngủ.",
    },
    'medal': {
        1: "Phần 1 (dây): giấy vuông, mặt hồng nhạt lên: gấp đôi theo đường dọc rồi mở ra (mũi tên).",
        2: "Gấp hai mép vào nếp giữa theo 2 đường nét đứt (mũi tên).",
        3: "Dải đỏ: gấp đôi theo đường nét đứt ngang (mũi tên xuống).",
        4: "Gấp đôi theo đường dọc (mũi tên), rồi lật mặt sau.",
        5: "Gấp hai góc dưới ra sau theo đường nét đứt (mũi tên vòng), được dây huy chương.",
        6: "Phần 2 (mặt huy chương): giấy vuông vàng nhạt, gấp đôi theo đường dọc và ngang rồi mở ra.",
        7: "Gấp 4 góc vào tâm theo 4 đường nét đứt chéo (mũi tên).",
        8: "Gấp 4 góc vào theo 4 đường nét đứt (mũi tên).",
        9: "Được hình bát giác vàng; lật mặt sau (mũi tên vòng).",
        10: "Dán mặt huy chương lên dây (mũi tên), dùng bút để vẽ.",
        11: "Vẽ số 1 và vòng nguyệt quế.",
        12: "Hoàn thành huy chương.",
    },
})

# batch 3: the 10 next shortest product models (12-13 steps)
DESC.update({
    'pumkin': {
        1: "Giấy vuông xoay hình thoi, mặt cam nhạt (mặt sau) hướng lên.",
        2: "Gấp đôi theo đường chéo được tam giác; gấp đôi tam giác theo nét đứt dọc rồi mở ra lấy nếp.",
        3: "Gấp góc trên xuống theo đường chéo nét đứt (mũi tên).",
        4: "Mở túi và ép dẹt (mũi tên đen) thành hình vuông; lật mặt sau.",
        5: "Mặt sau: gấp và ép dẹt túi còn lại tương tự (mũi tên khối) → đế vuông.",
        6: "Gấp các mép hai bên vào theo các đường nét đứt chéo, cả lớp trước và lớp sau (mũi tên vòng).",
        7: "Gấp hai mép phía trên vào theo nét đứt (mũi tên vòng ra sau).",
        8: "Gấp đỉnh trên và đỉnh dưới ra sau theo hai đường nét đứt ngang.",
        9: "Gấp hai góc bên ra sau theo nét đứt dọc → hình bát giác.",
        10: "Được thân bí ngô; dán cuống xoắn màu nâu bằng keo.",
        11: "Bí ngô đã gắn cuống.",
        12: "Hoàn thành quả bí ngô.",
    },
    'radish': {
        1: "Giấy vuông xoay hình thoi, mặt xanh lá lên: gấp đôi theo hai đường chéo rồi mở ra.",
        2: "Gấp góc dưới lên theo đường nét đứt ngang (mũi tên).",
        3: "Gấp hai góc bên ra sau theo đường chéo nét đứt rồi mở ra lấy nếp.",
        4: "Gấp cạnh phải vào đường giữa theo nét đứt, xuất phát từ góc dưới.",
        5: "Gấp phần vừa gấp ra lại theo nét đứt (gấp xếp ly).",
        6: "Bên trái: gấp cạnh trái vào đường giữa theo nét đứt.",
        7: "Gấp ra lại theo nét đứt (xếp ly bên trái).",
        8: "Gấp hai góc dưới của phần lá ra sau theo nét đứt chéo (mũi tên vòng).",
        9: "Gấp đỉnh xanh nhạt lên theo nét ngang; gấp hai góc bên của củ ra sau.",
        10: "Được củ cải; dùng bút tô phần củ.",
        11: "Phần củ tô màu đỏ hồng.",
        12: "Hoàn thành củ cải.",
    },
    'rocket': {
        1: "Giấy vuông xanh nhạt: gấp đôi theo nét đứt dọc rồi mở ra.",
        2: "Gấp hai mép vào nếp giữa theo hai nét đứt rồi mở ra (chia giấy làm 4).",
        3: "Gấp hai góc trên xuống theo hai đường chéo nét đứt.",
        4: "Được mái nhọn; gấp nửa phải sang trái theo nét đứt dọc.",
        5: "Gấp phần bên phải ra lại theo nét đứt.",
        6: "Gấp sang phải theo nét đứt dọc ở giữa.",
        7: "Gấp phần bên trái sang theo nét đứt → thân tên lửa hẹp.",
        8: "Cắt hai đường ngắn ở đáy và gấp hai góc theo nét đứt làm cánh.",
        9: "Lật mặt sau (mũi tên vòng).",
        10: "Được tên lửa; dùng bút để tô.",
        11: "Tô mũi đỏ, cánh cam và vẽ hai ô cửa tròn.",
        12: "Hoàn thành tên lửa.",
    },
    'strawberry': {
        1: "Giấy vuông xoay hình thoi, mặt hồng nhạt lên: gấp đôi theo đường chéo ngang, nửa trên xuống.",
        2: "Tam giác hồng: gấp đôi theo nét đứt dọc rồi mở ra lấy nếp.",
        3: "Gấp góc trên xuống theo đường chéo nét đứt, mở túi (mũi tên khối).",
        4: "Ép dẹt túi thành hình vuông (mũi tên đen).",
        5: "Lật mặt sau (mũi tên vòng).",
        6: "Gấp và ép dẹt túi bên này tương tự (mũi tên khối) → đế vuông.",
        7: "Xoay 180°.",
        8: "Gấp lớp trên ở đỉnh xuống theo đường nét đứt ngang.",
        9: "Gấp hai góc nhỏ ở trên xuống theo nét đứt chéo tạo cuống lá.",
        10: "Gấp hai góc bên và góc dưới ra sau theo nét đứt; dùng bút để vẽ.",
        11: "Vẽ các hạt trắng trên quả.",
        12: "Hoàn thành quả dâu tây.",
    },
    'tie': {
        1: "Giấy vuông xoay hình thoi, xanh nhạt: gấp đôi theo đường chéo dọc rồi mở ra.",
        2: "Gấp hai cạnh trên vào đường giữa theo hai nét đứt (hình diều).",
        3: "Lật mặt sau (mũi tên vòng).",
        4: "Gấp đỉnh trên xuống theo đường nét đứt ngang.",
        5: "Gấp mũi vừa gấp lên lại theo nét đứt (xếp ly làm nút cà vạt).",
        6: "Gấp phần trên ra sau theo nét đứt ngang.",
        7: "Lật mặt sau (mũi tên vòng).",
        8: "Gấp hai cạnh vào theo hai đường nét đứt.",
        9: "Lật mặt sau (mũi tên vòng).",
        10: "Được cà vạt; dùng bút để vẽ.",
        11: "Vẽ các sọc chéo.",
        12: "Hoàn thành cà vạt.",
    },
    'tomato': {
        1: "Giấy vuông xoay hình thoi, mặt hồng nhạt lên: gấp đôi theo đường chéo ngang, nửa trên xuống.",
        2: "Tam giác đỏ: gấp đôi theo nét đứt dọc rồi mở ra lấy nếp.",
        3: "Gấp góc trên xuống theo đường chéo nét đứt, mở túi (mũi tên khối).",
        4: "Ép dẹt túi thành hình vuông (mũi tên đen).",
        5: "Lật mặt sau (mũi tên vòng).",
        6: "Gấp và ép dẹt túi bên này tương tự (mũi tên khối) → đế vuông.",
        7: "Xoay 180°.",
        8: "Gấp đỉnh lớp trên ra sau theo đường nét đứt ngang.",
        9: "Gấp hai góc nhỏ ở trên ra sau theo nét đứt chéo (mũi tên vòng).",
        10: "Gấp hai góc bên và góc dưới ra sau theo nét đứt.",
        11: "Được quả cà chua với hai mũi lá nhỏ ở trên.",
        12: "Hoàn thành quả cà chua.",
    },
    'mouse': {
        1: "Giấy vuông xoay hình thoi: gấp hai cạnh trái vào đường chéo ngang theo nét đứt (hình diều).",
        2: "Gấp hai góc bên phải vào theo nét đứt rồi mở ra lấy nếp.",
        3: "Gấp lật vào trong hai góc phải theo nếp (mũi tên rỗng); xem hình phóng to.",
        4: "Gấp hai mép vào theo nét đứt (mũi tên).",
        5: "Gấp đầu nhọn trái ra sau theo nét đứt dọc (mũi tên vòng).",
        6: "Gấp hai góc bên trái ra sau theo nét đứt chéo.",
        7: "Gấp đôi theo đường giữa, nửa trên ra sau (mũi tên).",
        8: "Kéo tai lên và gấp xuống theo nét đứt.",
        9: "Gấp lật vào trong phần đầu (mũi tên rỗng); xem hình phóng to.",
        10: "Gấp xếp ly đuôi theo hai nét đứt (mũi tên).",
        11: "Gấp lật đuôi ra ngoài (mũi tên).",
        12: "Gấp lật đầu đuôi lên (mũi tên vòng).",
        13: "Vẽ mắt và mũi; hoàn thành con chuột.",
    },
    'mushroom': {
        1: "Giấy vuông xoay hình thoi, mặt tím lên: gấp đôi theo đường chéo dọc rồi mở ra.",
        2: "Gấp hai cạnh dưới vào đường giữa theo hai nét đứt (hình diều).",
        3: "Được hình diều; lật mặt sau.",
        4: "Gấp xếp ly phần trên theo hai đường nét đứt ngang (mũi tên).",
        5: "Gấp hai góc trên vào theo nét đứt chéo rồi mở ra lấy nếp.",
        6: "Mở túi bên phải và ép dẹt theo nếp (mũi tên rỗng); xem hình phóng to.",
        7: "Mở túi bên trái và ép dẹt tương tự.",
        8: "Gấp mũi nhọn dưới lên theo nét đứt (mũi tên).",
        9: "Gấp đỉnh trên xuống và hai góc bên vào theo nét đứt.",
        10: "Gấp các góc nhỏ ra sau; lật mặt sau.",
        11: "Được cây nấm: mũ tím, thân trắng.",
        12: "Dán các chấm tròn trắng lên mũ nấm.",
        13: "Hoàn thành cây nấm.",
    },
    'santa_claus': {
        1: "Giấy vuông xoay hình thoi, mặt hồng nhạt lên: gấp đôi theo hai đường chéo rồi mở ra.",
        2: "Gấp góc trên xuống theo đường nét đứt ngang.",
        3: "Gấp mũi đỏ lên lại theo nét đứt (mũi tên).",
        4: "Gấp xếp ly nhỏ ở mép trên theo nét đứt.",
        5: "Gấp góc dưới lên theo đường nét đứt ngang.",
        6: "Gấp phần trên xuống theo nét đứt; lật mặt sau.",
        7: "Gấp phần trên xuống theo nét đứt; lật mặt sau.",
        8: "Gấp hai góc trên xuống theo hai đường chéo nét đứt.",
        9: "Gấp hai bên vào theo nét đứt dọc.",
        10: "Gấp hai vạt dưới ra ngoài theo nét đứt làm tay áo; lật mặt sau.",
        11: "Được ông già Noel; dùng bút để vẽ.",
        12: "Vẽ mắt, mũi, má hồng, miệng và râu.",
        13: "Hoàn thành ông già Noel.",
    },
    'sword': {
        1: "Giấy A3 (297×420 mm), mặt xám lên (mặt kia trắng): gấp đôi theo đường dọc rồi mở ra.",
        2: "Gấp hai góc trên chéo xuống theo hai đường nét đứt rồi mở ra (dấu tròn đỏ).",
        3: "Gấp mép dưới lên theo nét đứt ngang.",
        4: "Cắt bỏ phần chữ nhật dưới, được hình vuông.",
        5: "Hình vuông xoay hình thoi: gấp hai góc vào điểm giữa theo nét đứt rồi mở ra.",
        6: "Gấp hai bên vào theo nếp → lục giác; gấp ra theo nét đứt.",
        7: "Lật mặt sau (mũi tên vòng), gấp hai bên vào theo nét đứt.",
        8: "Gấp góc dưới lên chạm dấu tròn; gấp phần dưới ra sau.",
        9: "Gấp hai góc nhỏ vào dấu tròn ở giữa; gấp mũi dưới lên làm chuôi.",
        10: "Gấp phần chuôi lên theo nét đứt rồi kéo xuống (mũi tên).",
        11: "Gấp hai mép lưỡi vào theo nét đứt → thanh kiếm.",
        12: "Mở phồng lưỡi và đốc kiếm thành hình khối.",
        13: "Hoàn thành thanh kiếm.",
    },
})

# batch 4: the next 10 shortest product models (14-18 steps)
DESC.update({
    'warplane': {
        1: "Giấy vuông 210×210 mm, mặt trắng lên (mặt kia xám): gấp đôi theo hai đường chéo rồi mở ra (dấu tròn đỏ).",
        2: "Gấp đôi theo đường dọc và đường ngang rồi mở ra.",
        3: "Gấp 4 góc vào tâm (dấu tròn) rồi mở ra lấy nếp.",
        4: "Gấp hai mép vào nếp giữa theo hai nét đứt dọc (mũi tên).",
        5: "Mặt xám: gấp mép trên và mép dưới vào giữa theo nét đứt rồi mở ra.",
        6: "Kéo hai vạt trong ra hai bên theo mũi tên.",
        7: "Ép dẹt phần trên thành hình thang; kéo hai vạt dưới ra hai bên.",
        8: "Ép dẹt phần dưới, gấp đôi mô hình theo đường giữa (mũi tên).",
        9: "Gấp lật vào trong mũi máy bay (mũi tên đỏ); mở cánh theo mũi tên.",
        10: "Gấp lật vào trong đuôi và chỉnh cánh (mũi tên đỏ).",
        11: "Gấp lật hai đầu cánh đuôi vào trong (mũi tên đỏ); gấp cánh xuống theo nét đứt.",
        12: "Gấp hai cánh xuống hai bên theo nét đứt (mũi tên).",
        13: "Được máy bay chiến đấu: thân dẹt, hai cánh đuôi dựng lên.",
        14: "Hoàn thành máy bay chiến đấu.",
    },
    'fog': {
        1: "Giấy vuông, mặt màu lên: gấp đôi theo đường ngang, nửa dưới lên trên.",
        2: "Gấp đôi theo nét đứt dọc (phải sang trái).",
        3: "Mở túi và ép dẹt theo đường chéo nét đứt (mũi tên).",
        4: "Được hình tam giác; lật mặt sau (mũi tên vòng).",
        5: "Mở túi bên này và ép dẹt tương tự → đế tam giác.",
        6: "Gấp hai cạnh lớp trên lên theo hai nét đứt (mũi tên vòng) làm chân trước.",
        7: "Lật mặt sau (mũi tên vòng).",
        8: "Gấp mũi dưới lên theo nét đứt ngang.",
        9: "Gấp hai cạnh vào giữa theo nét đứt chéo (mũi tên).",
        10: "Được thân ếch với hai chân trước và hai chân sau.",
        11: "Gấp đỉnh nhỏ xuống (mũi tên); lật mặt sau.",
        12: "Gấp hai góc trên ra sau theo nét đứt làm mắt.",
        13: "Được con ếch.",
        14: "Dán hai mắt tròn.",
        15: "Hoàn thành con ếch.",
    },
    'hatchet': {
        1: "Giấy A3 (297×420 mm), mặt xanh lên (mặt kia trắng): gấp đôi theo đường dọc rồi mở ra.",
        2: "Gấp hai góc trên chéo xuống theo hai đường nét đứt rồi mở ra (dấu tròn đỏ).",
        3: "Gấp mép dưới lên theo đường nét đứt ngang.",
        4: "Cắt rời thành tờ vuông 1 và dải 2.",
        5: "Tờ 1: gấp 4 góc vào tâm (dấu tròn) rồi mở ra.",
        6: "Lật mặt trắng; gấp 4 góc ra sau theo nét đứt (mũi tên).",
        7: "Gấp 4 góc vào tâm (dấu tròn).",
        8: "Lật mặt sau (mũi tên vòng).",
        9: "Kéo các vạt ra theo mũi tên, ép dẹt.",
        10: "Gấp hai đầu trên và dưới vào theo nét đứt (mũi tên).",
        11: "Được lưỡi rìu.",
        12: "Dải 2: gấp đôi theo nét đứt, rồi gấp xếp nhiều lần thành thanh mảnh.",
        13: "Cuộn chặt thành cán rìu; cắm cán vào lưỡi (mũi tên).",
        14: "Được chiếc rìu: lưỡi trắng, cán xanh.",
        15: "Hoàn thành chiếc rìu.",
    },
    'sea_lion': {
        1: "Giấy vuông xoay hình thoi, mặt màu nhạt lên: gấp đôi theo đường chéo ngang rồi mở ra.",
        2: "Gấp hai cạnh trái vào đường giữa theo hai nét đứt (hình diều).",
        3: "Gấp hai góc phải vào theo nét đứt (mũi tên).",
        4: "Gấp hai mép vào theo nét đứt (mũi tên).",
        5: "Gấp đôi theo đường giữa, nửa dưới ra sau (mũi tên).",
        6: "Kéo hai vạt nhỏ ra theo mũi tên hai chiều.",
        7: "Gấp lật ra ngoài phần cổ lên theo nét đứt (mũi tên).",
        8: "Gấp lật ra ngoài phần đầu theo nét đứt.",
        9: "Được đầu hải cẩu; gấp lật vào trong mõm theo nét đứt.",
        10: "Gấp mõm lên theo nét đứt (mũi tên).",
        11: "Gấp vạt dưới ra ngoài theo nét đứt làm vây trước.",
        12: "Gấp vây trước xuống theo nét ngang; gấp lật đuôi lên theo nét đứt.",
        13: "Được con hải cẩu với vây trước và đuôi.",
        14: "Dán mắt.",
        15: "Hoàn thành con hải cẩu.",
    },
    'flying_shuriken': {
        1: "Chuẩn bị giấy A4.",
        2: "Gấp đôi tờ giấy theo chiều dài.",
        3: "Gấp tiếp thành dải hẹp, miết chặt.",
        4: "Mở ra, được dải giấy có các nếp dọc.",
        5: "Gấp hai mép vào nếp giữa.",
        6: "Gấp chéo góc trên xuống.",
        7: "Gấp đôi dải theo chiều dọc.",
        8: "Gấp chéo đầu dải lại.",
        9: "Miết nếp chéo thành mũi nhọn.",
        10: "Mở nhẹ để kiểm tra mũi nhọn.",
        11: "Được một dải giấy có đầu vát.",
        12: "Làm 4 dải giống nhau (x4).",
        13: "Đan dải trắng ngang qua hai dải xanh.",
        14: "Đan dải thứ tư, siết các dải vào nhau.",
        15: "Kéo chặt các dải ở giữa.",
        16: "Hoàn thành phi tiêu bốn cánh.",
    },
    'brontosaurus': {
        1: "Giấy vuông 210×210 mm xoay hình thoi, mặt xanh lên: gấp đôi theo hai đường chéo rồi mở ra (dấu tròn).",
        2: "Gấp đôi theo hai đường dọc, ngang rồi mở ra.",
        3: "Gấp hai góc bên vào điểm dưới (dấu tròn) theo nếp.",
        4: "Được hình diều; lật mặt sau và gấp hai góc vào điểm dưới (dấu tròn).",
        5: "Mở rộng hai bên (mũi tên) và ép dẹt.",
        6: "Gấp hai cạnh dưới vào giữa (mũi tên) → hình nhọn dài.",
        7: "Gấp mũi trên xuống theo mũi tên rồi mở ra lấy nếp.",
        8: "Gấp cánh hoa phần giữa lên (mũi tên); xem hình phóng to.",
        9: "Gấp hai góc dưới vào (dấu tròn); gấp mũi dưới lên.",
        10: "Gấp cánh hoa phần dưới (mũi tên); xem hình phóng to.",
        11: "Gấp đôi mô hình theo đường giữa (mũi tên vòng).",
        12: "Kéo các chân xuống theo nét đứt (mũi tên).",
        13: "Gấp lật ra ngoài phần cổ lên (mũi tên đỏ).",
        14: "Gấp lật vào trong đầu (mũi tên đỏ); xem hình phóng to.",
        15: "Gấp lật đầu xuống theo nét đứt.",
        16: "Được khủng long cổ dài.",
        17: "Hoàn thành khủng long cổ dài.",
    },
    'hidden_blade': {
        1: "Giấy A4 (210×297 mm) x2, mặt trắng lên: gấp đôi theo đường dọc và ngang rồi mở ra.",
        2: "Gấp hai mép vào nếp giữa theo hai nét đứt (mũi tên).",
        3: "Gấp đôi phần trên xuống; gấp hai góc trên chéo xuống rồi mở ra.",
        4: "Gấp lật vào trong hai góc trên (mũi tên đỏ) → đầu nhọn.",
        5: "Gấp hai cạnh vào giữa theo nét đứt; gấp hai góc trên.",
        6: "Được lưỡi dao; lật mặt sau và gấp hai góc nhỏ.",
        7: "Lật mặt sau; gấp phần chuôi lên theo nét đứt.",
        8: "Gấp góc dưới lên theo nét đứt → chuôi dao.",
        9: "Được lưỡi dao ẩn.",
        10: "Tờ A4 thứ hai: gấp đôi theo đường ngang.",
        11: "Gấp hai cạnh vào giữa theo nét đứt → thu gọn lưỡi dao.",
        12: "Cắt đôi tờ giấy thứ hai.",
        13: "Gấp đôi nửa tờ theo nét đứt, rồi gấp tiếp.",
        14: "Gấp xếp thành dải dài làm vòng đeo tay.",
        15: "Uốn dải thành vòng và lồng vào chuôi dao (mũi tên).",
        16: "Đeo vòng vào cổ tay, lưỡi dao nằm dọc cánh tay.",
        17: "Hoàn thành dao ẩn.",
    },
    't_rex': {
        1: "Giấy vuông xoay hình thoi, mặt trắng lên: gấp đôi theo đường chéo dọc rồi mở ra (dấu tròn).",
        2: "Gấp đôi theo đường chéo ngang: góc trên xuống góc dưới.",
        3: "Gấp đôi tam giác (dấu tròn) rồi mở ra.",
        4: "Mở túi và ép dẹt thành hình vuông (mũi tên khối).",
        5: "Lật mặt sau, ép dẹt túi còn lại → đế vuông.",
        6: "Gấp hai cạnh dưới vào giữa và góc trên xuống, rồi mở ra lấy nếp.",
        7: "Gấp cánh hoa: nâng lớp trên lên theo nếp (mũi tên).",
        8: "Được hình cánh hoa; lật mặt sau.",
        9: "Gấp cánh hoa mặt này tương tự (mũi tên).",
        10: "Gấp hai cạnh vào giữa rồi gấp mũi xuống theo nét đứt.",
        11: "Gấp lật ra ngoài hai mũi nhọn làm cổ và đuôi.",
        12: "Gấp lật vào trong đầu (mũi tên đỏ); xem hình phóng to.",
        13: "Gấp lật chân trước (mũi tên đỏ); xem hình phóng to.",
        14: "Gấp chân sau xuống theo nét đứt.",
        15: "Gấp lật chân sau (mũi tên đỏ); xem hình phóng to.",
        16: "Gấp lật bàn chân (mũi tên đỏ).",
        17: "Hoàn thành khủng long bạo chúa.",
    },
    'toy_double_barrel_gun': {
        1: "Chuẩn bị 2 tờ A4 (210×297 mm): một hồng, một vàng.",
        2: "Tờ hồng: gấp đôi theo đường dọc (mũi tên).",
        3: "Gấp đôi tiếp theo chiều dọc → dải hẹp.",
        4: "Gấp đôi dải theo nét đứt ngang rồi mở ra.",
        5: "Gấp phần dưới lên; gấp chéo phần trên theo nét đứt (mũi tên).",
        6: "Được báng súng gập chéo.",
        7: "Tờ vàng: gấp đôi theo đường ngang.",
        8: "Cắt đôi thành tờ 1 và tờ 2.",
        9: "Tờ 1: gấp đôi hai lần theo nét đứt dọc.",
        10: "Gấp tiếp thành dải hẹp.",
        11: "Quấn dải vàng quanh báng súng (mũi tên).",
        12: "Siết chặt vòng quấn ở đầu báng.",
        13: "Tờ 2: gấp đôi rồi cắt đôi.",
        14: "Cuộn hai nửa thành hai ống tròn làm nòng.",
        15: "Cắm hai nòng vào vòng quấn (mũi tên).",
        16: "Được súng hai nòng.",
        17: "Hoàn thành súng hai nòng.",
    },
    'ninja_star': {
        1: "Hai dải giấy (cam và vàng), mặt nâu lên: gấp chéo hai đầu theo nét đứt.",
        2: "Được hai mảnh: hai đầu tam giác gấp ngược chiều nhau.",
        3: "Gấp chéo phần giữa theo nét đứt.",
        4: "Được hai mảnh hình bình hành.",
        5: "Đặt mảnh vàng chéo lên mảnh cam.",
        6: "Gấp góc cam xuống, nhét vào túi mảnh vàng (dùng que hỗ trợ).",
        7: "Nhét góc cam vào túi.",
        8: "Gấp góc vàng lên theo nét đứt (mũi tên).",
        9: "Nhét góc vàng vào túi.",
        10: "Gấp góc cam theo nét đứt chéo (mũi tên).",
        11: "Nhét góc cam vào túi.",
        12: "Tiếp tục với góc còn lại.",
        13: "Gấp góc cam vào túi (mũi tên rỗng).",
        14: "Lật mặt sau.",
        15: "Gấp góc vàng vào túi.",
        16: "Nhét góc tiếp theo bằng que.",
        17: "Nhét góc cuối cùng.",
        18: "Hoàn thành phi tiêu ninja.",
    },
})

# batch 5: the next 10 shortest product models (19-25 steps)
DESC.update({
    'kunai': {
        1: 'Giấy vuông trắng (mặt kia vàng): gấp đôi theo đường dọc rồi mở ra.',
        2: 'Gấp đôi theo đường chéo rồi mở ra.',
        3: 'Gấp đôi theo đường chéo còn lại rồi mở ra.',
        4: 'Gấp đôi, cắt theo nếp được 2 nửa; dùng một nửa.',
        5: 'Gấp đôi nửa tờ theo chiều dọc rồi mở ra.',
        6: 'Gấp hai góc trên vào giữa, gấp chéo hai góc dưới → hình thoi vàng.',
        7: 'Gấp đôi hình thoi theo đường giữa rồi mở ra.',
        8: 'Làm 2 hình thoi giống nhau.',
        9: 'Lồng hai hình thoi vào nhau thành mũi dao.',
        10: 'Tờ thứ hai: gấp đôi rồi cắt làm 2.',
        11: 'Cuộn chặt một nửa tờ quanh que thành ống.',
        12: 'Rút que ra, được ống giấy làm cán.',
        13: 'Cắm cán vào mũi dao.',
        14: 'Gấp xếp các mép mũi dao ôm chặt cán.',
        15: 'Xoay 180°, gấp chặt mặt còn lại.',
        16: 'Nửa tờ còn lại: gấp chéo rồi cuộn thành dải mảnh.',
        17: 'Uốn dải thành vòng và lồng vào đầu cán.',
        18: 'Gắn vòng vào cán, chỉnh lại dao.',
        19: 'Hoàn thành dao kunai.',
    },
    'ninja_men': {
        1: 'Giấy vuông xoay hình thoi: gấp hai cạnh trên vào đường giữa.',
        2: 'Gấp hai cạnh dưới vào đường giữa.',
        3: 'Mở túi phía trên và ép dẹt (xem hình phóng to).',
        4: 'Gấp đôi lấy nếp rồi mở ra.',
        5: 'Gấp mũi trên xuống 1/2 lấy nếp rồi mở ra.',
        6: 'Gấp tiếp 1/2 lấy nếp rồi mở ra.',
        7: 'Mở túi và ép dẹt theo nếp (xem hình phóng to).',
        8: 'Gấp lấy nếp rồi mở ra.',
        9: 'Cuộn phần trên xuống.',
        10: 'Gấp hai góc vào trong.',
        11: 'Gấp hai vạt lên theo nét đứt.',
        12: 'Gấp hai bên ra sau.',
        13: 'Gấp xếp ly phần giữa.',
        14: 'Lật mặt sau.',
        15: 'Gấp chéo phần dưới sang phải.',
        16: 'Gấp vạt sang trái làm tay.',
        17: 'Lật mặt sau.',
        18: 'Vẽ mắt là xong ninja.',
        19: 'Hoàn thành ninja.',
    },
    'cute_cat': {
        1: 'Chuẩn bị 2 tờ giấy cam (6×3 inch và 2,6×1,5 inch).',
        2: 'Tờ lớn: gấp đôi rồi cắt theo nếp.',
        3: 'Gấp đôi theo chiều dọc.',
        4: 'Gấp chéo hai góc trên rồi mở ra.',
        5: 'Mở ra, được nếp chéo.',
        6: 'Gấp hai góc trên vào trong theo nếp.',
        7: 'Gấp mép trên xuống rồi mở ra.',
        8: 'Gấp hai mép vào giữa rồi mở ra.',
        9: 'Gấp ống thân mèo dọc theo các nếp.',
        10: 'Gấp tạo chân và đuôi theo các bước nhỏ.',
        11: 'Xoay 90°, mở phần đầu.',
        12: 'Gấp tạo tai mèo.',
        13: 'Gấp hai góc tai và miết phẳng.',
        14: 'Xoay 180°, gấp mặt mèo.',
        15: 'Gấp thân mèo thu nhỏ dần xuống dưới.',
        16: 'Xoay, gấp chân sau.',
        17: 'Gấp hai bên thân vào giữa.',
        18: 'Uốn cong đuôi mèo.',
        19: 'Chỉnh dáng ngồi của mèo.',
        20: 'Hoàn thành mèo con.',
    },
    'dinosaur': {
        1: 'Giấy vuông xoay hình thoi, mặt trắng lên: gấp đôi theo hai đường chéo rồi mở ra.',
        2: 'Gấp đôi theo hai đường dọc, ngang rồi mở ra.',
        3: 'Gấp hai góc trên vào điểm giữa (dấu tròn) rồi mở ra.',
        4: 'Gấp hai góc trên vào dấu tròn rồi mở ra.',
        5: 'Gấp góc trái vào theo nếp.',
        6: 'Gấp dải xanh vào theo nếp (xem hình phóng to).',
        7: 'Gấp lật vào trong hai góc trên (mũi tên đỏ).',
        8: 'Gấp hai góc bên vào điểm dưới (dấu tròn).',
        9: 'Gấp hai góc bên lên chạm đỉnh (dấu tròn).',
        10: 'Gấp góc dưới lên chạm đỉnh rồi mở ra.',
        11: 'Gấp nửa dưới lên theo nếp.',
        12: 'Gấp hai bên vào giữa theo dấu tròn.',
        13: 'Gấp cánh hoa phần giữa (mũi tên).',
        14: 'Gấp hai vạt nhỏ ra hai bên.',
        15: 'Gấp hai vạt dưới ra ngoài làm chân.',
        16: 'Gấp hai chân ra sau.',
        17: 'Gấp đôi mô hình, kéo cổ và đuôi lên.',
        18: 'Gấp lật vào trong đầu (xem hình phóng to).',
        19: 'Được khủng long.',
        20: 'Hoàn thành khủng long.',
    },
    'dragon': {
        1: 'Giấy vuông xoay hình thoi: gấp đôi theo đường chéo rồi mở ra.',
        2: 'Gấp đôi theo đường chéo còn lại.',
        3: 'Lật mặt sau.',
        4: 'Gấp đôi theo đường dọc rồi mở ra.',
        5: 'Gấp đôi theo đường ngang rồi mở ra.',
        6: 'Gấp theo các nếp thành đế vuông.',
        7: 'Gấp hai cạnh vào giữa rồi mở ra.',
        8: 'Gấp cánh hoa: nâng lớp trên lên theo nếp.',
        9: 'Lật mặt sau, gấp cánh hoa tương tự.',
        10: 'Gấp hai cạnh vào giữa.',
        11: 'Lật mặt sau, gấp hai cạnh vào giữa.',
        12: 'Gấp hai cạnh vào giữa lần nữa cho thon.',
        13: 'Gấp lật ra ngoài cổ và đuôi.',
        14: 'Gấp lật vào trong làm đầu (xem hình phóng to).',
        15: 'Gấp lật đầu xuống (mũi tên đỏ).',
        16: 'Gấp tạo mõm rồng (xem hình phóng to).',
        17: 'Gấp cánh xuống theo nét đứt.',
        18: 'Gấp xếp nếp cánh.',
        19: 'Mở cánh theo các nếp.',
        20: 'Được con rồng.',
        21: 'Hoàn thành con rồng.',
    },
    'puppet_lips': {
        1: 'Giấy vuông, mặt trắng lên: gấp đôi theo đường chéo.',
        2: 'Gấp góc phải lên chạm đỉnh.',
        3: 'Mở ra và gấp góc còn lại tương tự.',
        4: 'Được hình phong bì với các nếp chéo.',
        5: 'Mở góc trái và gấp vào trong.',
        6: 'Gấp tiếp góc vào trong.',
        7: 'Kéo vạt ra ngoài.',
        8: 'Gấp vạt vào theo nếp.',
        9: 'Mở giấy ra, được các nếp gấp.',
        10: 'Gấp mép dưới lên theo nếp.',
        11: 'Đẩy hai góc dưới vào trong.',
        12: 'Gấp tương tự cho cả 4 góc.',
        13: 'Mở phần giữa ra, thấy mặt đỏ.',
        14: 'Kéo hai bên ra, đẩy phần giữa lên.',
        15: 'Gập đôi mô hình.',
        16: 'Mở ra thành hình môi.',
        17: 'Ép dẹt phần môi.',
        18: 'Gấp mép trên ra sau.',
        19: 'Gấp hai bên ra sau làm tay cầm.',
        20: 'Kéo hai tay cầm để môi mở ra, khép lại.',
        21: 'Hoàn thành đôi môi biết nói.',
    },
    'camel': {
        1: 'Giấy vuông xoay hình thoi: gấp đôi theo đường chéo.',
        2: 'Gấp đôi theo đường chéo còn lại.',
        3: 'Xoay 180°, lật mặt sau.',
        4: 'Gấp đôi theo đường dọc rồi mở ra.',
        5: 'Gấp đôi theo đường ngang rồi mở ra.',
        6: 'Gấp theo các nếp thành đế vuông.',
        7: 'Gấp hai cạnh vào giữa rồi mở ra.',
        8: 'Gấp góc trên xuống rồi mở ra.',
        9: 'Gấp cánh hoa theo nếp.',
        10: 'Xoay 180°.',
        11: 'Gấp hai cạnh vào giữa rồi mở ra.',
        12: 'Gấp cánh hoa mặt còn lại.',
        13: 'Gấp hai cạnh vào giữa, xoay 180°.',
        14: 'Kéo hai vạt dưới xuống làm chân.',
        15: 'Gấp lật vào trong làm cổ (xoay 90°).',
        16: 'Gấp lật tạo chân sau (xoay 90°).',
        17: 'Gấp lật tạo bướu.',
        18: 'Gấp lật đầu và mõm.',
        19: 'Gấp lật đuôi, xoay 180°.',
        20: 'Gấp tạo đầu lạc đà.',
        21: 'Gấp tạo mõm và cổ.',
        22: 'Chỉnh chân cho đứng vững.',
        23: 'Hoàn thành lạc đà.',
    },
    'finger_trap': {
        1: 'Giấy vuông xoay hình thoi, mặt cam lên: gấp đôi theo đường chéo ngang rồi mở ra.',
        2: 'Lật mặt trắng, gấp đôi theo đường chéo rồi mở ra.',
        3: 'Gấp đôi theo đường chéo dọc rồi mở ra.',
        4: 'Gấp đôi rồi mở ra.',
        5: 'Gấp đôi theo đường chéo nét đứt.',
        6: 'Mở ra.',
        7: 'Gấp đôi theo đường chéo còn lại.',
        8: 'Mở ra.',
        9: 'Được các nếp chéo và dọc ngang.',
        10: 'Gập theo các nếp thành đế vuông.',
        11: 'Được đế vuông.',
        12: 'Gấp hai cạnh vào giữa.',
        13: 'Gấp tiếp cho thon.',
        14: 'Mở hết ra.',
        15: 'Cắt 4 đường nhỏ ở 4 góc.',
        16: 'Gấp các vạt theo nếp.',
        17: 'Được ngôi sao 4 cánh.',
        18: 'Gấp 4 đầu cánh vào giữa.',
        19: 'Được hình chữ thập.',
        20: 'Đẩy các góc vào trong (dùng nhíp).',
        21: 'Gấp vạt vào theo nét đỏ.',
        22: 'Đẩy cả 4 góc vào trong.',
        23: 'Ép các nếp giữa.',
        24: 'Hoàn thành bẫy ngón tay.',
    },
    'heavy_tank': {
        1: 'Giấy A4 xanh lá: gấp đôi theo đường dọc và ngang rồi mở ra.',
        2: 'Cắt thành 3 tờ: 1, 2, 3.',
        3: 'Tờ 1: gấp đôi theo chiều dọc; gấp chéo các góc rồi mở ra.',
        4: 'Gấp hai đầu vào theo nếp (dấu tròn).',
        5: 'Gập thành hai mũi tam giác; gấp hai vạt ra hai bên.',
        6: 'Gấp các góc nhỏ ở đầu nhọn; lật mặt sau.',
        7: 'Mở túi và ép dẹt (mũi tên đỏ); lật mặt sau.',
        8: 'Gấp mũi dưới lên theo nét đứt.',
        9: 'Lật mặt sau; gấp hai mép vào giữa.',
        10: 'Kéo các vạt ra, dựng thành thân xe tăng.',
        11: 'Tờ 2: gấp đôi theo chiều dọc rồi mở ra.',
        12: 'Gấp hai mép vào giữa.',
        13: 'Gấp chéo các góc rồi mở ra.',
        14: 'Gấp hai đầu vào theo nếp (dấu tròn).',
        15: 'Gập thành hai mũi tam giác.',
        16: 'Gấp lấy nếp ở mũi trên.',
        17: 'Đặt tháp pháo lên thân xe (mũi tên đỏ).',
        18: 'Gấp mũi dưới lên, ép dẹt hai bên (mũi tên đỏ).',
        19: 'Được tháp pháo gắn trên thân xe.',
        20: 'Tờ 3: cắt đôi.',
        21: 'Cuộn thành ống làm nòng pháo.',
        22: 'Cắm nòng pháo vào tháp, gấp các vạt nhỏ.',
        23: 'Được xe tăng hạng nặng.',
        24: 'Hoàn thành xe tăng hạng nặng.',
    },
    'fighter_jet': {
        1: 'Chuẩn bị giấy A4 xanh dương và giấy 85×85 mm xanh lá.',
        2: 'Giấy xanh lá: gấp đôi nhiều lần thành dải, gấp chữ V làm buồng lái.',
        3: 'Giấy A4: gấp chéo hai góc trên rồi mở ra.',
        4: 'Gấp đôi theo đường dọc và ngang rồi mở ra.',
        5: 'Gập phần trên thành mái nhọn.',
        6: 'Gấp hai mép dưới vào giữa.',
        7: 'Gấp hai cạnh mái vào giữa rồi mở ra.',
        8: 'Gấp hai cạnh mái vào theo nếp.',
        9: 'Gấp hai vạt ra hai bên làm cánh.',
        10: 'Gấp các vạt vào trong.',
        11: 'Gấp vạt phải sang trái.',
        12: 'Gấp vạt trái sang phải.',
        13: 'Gấp vạt chéo sang phải.',
        14: 'Gấp vạt chéo sang trái.',
        15: 'Gấp hai góc dưới lên chạm dấu tròn.',
        16: 'Gấp phần dưới vào, gấp các góc nhỏ.',
        17: 'Gấp hai bên ra sau.',
        18: 'Gấp hai vạt ra sau.',
        19: 'Lật mặt sau.',
        20: 'Gắn buồng lái xanh lá vào thân.',
        21: 'Gấp mũi máy bay vào.',
        22: 'Được thân máy bay với buồng lái.',
        23: 'Gập đôi, dựng cánh đuôi (mũi tên đỏ).',
        24: 'Được máy bay chiến đấu.',
        25: 'Hoàn thành máy bay chiến đấu.',
    },
})

NAMES = {'car': 'Car', 'van': 'Van', 'whale': 'Whale', 'convertible': 'Convertible', 'knife': 'Knife',
         'ninja_face': 'Ninja Face', 'popper': 'Popper', 'rabbit': 'Rabbit', 'scattergun': 'Scattergun',
         'stealth_fighter_jet': 'Stealth Fighter Jet', 'banana': 'Banana', 'cat': 'Cat', 'claws': 'Claws',
         'duck': 'Duck', 'eggplant': 'Eggplant', 'envelope_simple': 'Envelope (simple)', 'grass': 'Grass',
         'pencil': 'Pencil', 'penguin': 'Penguin', 'plane': 'Plane', 'taxi': 'Taxi', 'tree': 'Tree',
         'truck': 'Truck', 'tulip': 'Tulip', 'yacht': 'Yacht', 'axe': 'Axe', 'elephant': 'Elephant',
         'karambit': 'Karambit', 'modular_shuriken': 'Modular Shuriken', 'jet': 'Jet', 'sunflower': 'Sunflower',
         'tank': 'Tank', 'darts': 'Darts', 'lamp': 'Lamp', 'medal': 'Medal',
         'pumkin': 'Pumpkin', 'radish': 'Radish', 'rocket': 'Rocket', 'strawberry': 'Strawberry', 'tie': 'Tie',
         'tomato': 'Tomato', 'mouse': 'Mouse', 'mushroom': 'Mushroom', 'santa_claus': 'Santa Claus', 'sword': 'Sword',
         'warplane': 'Warplane', 'fog': 'Frog', 'hatchet': 'Hatchet', 'sea_lion': 'Sea Lion',
         'flying_shuriken': 'Flying Shuriken', 'brontosaurus': 'Brontosaurus', 'hidden_blade': 'Hidden Blade',
         't_rex': 'T-Rex', 'toy_double_barrel_gun': 'Toy Double Barrel Gun', 'ninja_star': 'Ninja Star',
         'kunai': 'Kunai', 'ninja_men': 'Ninja', 'cute_cat': 'Cute Cat', 'dinosaur': 'Dinosaur', 'dragon': 'Dragon',
         'puppet_lips': 'Puppet Lips', 'camel': 'Camel', 'finger_trap': 'Finger Trap', 'heavy_tank': 'Heavy Tank',
         'fighter_jet': 'Fighter Jet'}

# key: (accent, colour for neutral grey paper)
MODELS = {
    'car': ('#8DB9E6', None),
    'van': ('#F2C22E', None),
    'whale': ('#5B73D3', None),
    'convertible': ('#58B33A', None),
    'knife': ('#B9BCC6', None),
    'ninja_face': ('#433B5C', None),
    'popper': ('#9C9CA3', None),
    'rabbit': ('#9DB0BE', None),
    'scattergun': ('#F2E01B', None),
    'stealth_fighter_jet': ('#EC8E8B', None),
    'banana': ('#F7D25E', None),
    'cat': ('#F39318', None),
    'claws': ('#7AA8F2', None),
    'duck': ('#A6BBCB', None),
    'eggplant': ('#7D45A8', None),
    'envelope_simple': ('#5ADFCB', None),
    'grass': ('#34B527', None),
    'pencil': ('#F2901F', None),
    'penguin': ('#9289BD', None),
    'plane': ('#66CBFC', None),
    'taxi': ('#FDB31F', None),
    'tree': ('#1FAE5F', None),
    'truck': ('#F58B4C', None),
    'tulip': ('#FF6655', None),
    'yacht': ('#21C7D8', None),
    'axe': ('#C9CBD0', None),
    'elephant': ('#5E6E7A', None),
    'karambit': ('#FFC45C', None),
    'modular_shuriken': ('#F58A3A', None),
    'jet': ('#D99BF2', None),
    'sunflower': ('#FDCB45', None),
    'tank': ('#5DC21E', None),
    'darts': ('#7AA8F2', None),
    'lamp': ('#FF9A4D', None),
    'medal': ('#FF5257', None),
    'pumkin': ('#F89540', None),
    'radish': ('#3BAA48', None),
    'rocket': ('#5AADEA', None),
    'strawberry': ('#EF5A84', None),
    'tie': ('#3894D2', None),
    'tomato': ('#E64B44', None),
    'mouse': ('#B39DF5', None),
    'mushroom': ('#B39DF5', None),
    'santa_claus': ('#E43D45', None),
    'sword': ('#A9ABAF', None),
    'warplane': ('#8E8F92', None),
    'fog': ('#F56C6C', None),
    'hatchet': ('#7FAEF2', None),
    'sea_lion': ('#62D9D2', None),
    'flying_shuriken': ('#8FD3EC', None),
    'brontosaurus': ('#8BE88A', None),
    'hidden_blade': ('#7FAEF2', None),
    't_rex': ('#8BE88A', None),
    'toy_double_barrel_gun': ('#F59497', None),
    'ninja_star': ('#F55B27', None),
    'kunai': ('#F2D12E', '#F4F0E6'),          # neutral greys = the white sheet in shade
    'ninja_men': ('#8A8A8A', None),
    'cute_cat': ('#F0A12A', None),
    'dinosaur': ('#8BE88A', None),
    'dragon': ('#8BE88A', None),
    'puppet_lips': ('#E8322E', None),
    'camel': ('#D9AE6A', None),
    'finger_trap': ('#FF9A1F', '#F2EEE6'),     # white side: greys are the white sheet in shade
    'heavy_tank': ('#6CD33A', None),
    'fighter_jet': ('#9CC8F2', None),
}


FINAL_DRAWING = {'mouse'}
ALL_PHOTO = set()
# photo collages / 3D renders with Before-After panels: redrawn with collage.py, layout kept.
# key: steps (None = every step but the finished photo, 'all' = every step)
COLLAGE = {'kunai': None, 'cute_cat': None, 'dragon': range(1, 8), 'puppet_lips': None, 'camel': None,
           'finger_trap': 'all'}
collage.GREY_TABLE.add('kunai')
collage.WHITE_PAGE.add('finger_trap')
collage.SKIN.add('puppet_lips')          # real hands in the photos (others have drawn hand icons)
SRC_NAME = {'envelope_simple': 'envelope'}    # product 'envelope' clashes with the Christmas envelope


def _is_photo(name):
    import numpy as np
    from PIL import Image
    b, n = name.rsplit('_', 1)
    a = np.asarray(Image.open(os.path.join(SRC, f'{SRC_NAME.get(b, b)}_{n}.webp')).convert('RGBA'))[..., 3]
    return (a < 128).mean() > 0.2          # cut-out photos have a transparent ground


# own palette per model (prompt §3/§4): papers move to a neighbouring shade so the colour clearly differs
# from the original (about dE 25-35) while the model stays recognisable.
# (hue shift in degrees, lightness factor, saturation factor, tint for white/grey paper or None)
RECOLOUR = {
    'car': (-40, 0.92, 1.05, None),            # pale blue -> aqua / teal
    'van': (-9, 1.04, 1.0, None),             # lemon yellow -> amber
    'whale': (30, 0.92, 0.95, None),            # blue -> indigo violet
    'convertible': (40, 0.95, 0.9, None),      # grass green -> teal green
    'knife': (0, 1.0, 1.0, '#C9D4E2'),         # white A4 -> pale steel blue
    'ninja_face': (-45, 1.08, 1.35, None),     # see DARK_TO: every dark paper becomes one midnight blue      # purple navy -> midnight blue
    'popper': (0, 1.0, 1.0, '#FFFFFF'),        # grey -> blue slate grey (GREY_TO)
    'rabbit': (0, 1.0, 1.0, '#FFFFFF'),        # blue grey -> warm taupe (GREY_TO)
    'scattergun': (-12, 1.0, 0.95, None),      # bright yellow -> golden orange
    'stealth_fighter_jet': (-30, 0.95, 1.0, None),
    'banana': (15, 0.97, 1.2, None),            # pale lemon -> fresh lime-yellow
    'cat': (-14, 0.92, 1.0, None),             # orange -> ginger / red-orange
    'claws': (-26, 0.95, 1.0, None),           # cornflower blue -> cyan teal (skin kept)
    'duck': (-62, 0.95, 1.35, None),            # blue grey -> sage green grey
    'eggplant': (40, 0.88, 1.0, None),
    'envelope_simple': (52, 0.95, 1.0, None),  # mint teal -> sky / cornflower blue
    'grass': (-26, 0.95, 1.0, None),           # green -> fresh yellow-green
    'pencil': (-16, 0.85, 1.1, None),          # orange hair -> russet (skin kept, see LIGHT_KEEP)
    'penguin': (-58, 0.82, 1.15, None),        # lilac -> slate indigo blue
    'plane': (-40, 0.95, 1.05, None),          # sky blue -> turquoise
    'taxi': (9, 1.05, 1.0, None),              # amber -> lemon yellow (blue windows kept)
    'tree': (-38, 0.98, 1.0, None),            # emerald -> leaf / yellow green (brown trunk kept)
    'truck': (-16, 0.92, 1.05, None),          # orange -> tomato red (windows, wheels kept)
    'tulip': (-28, 0.95, 1.0, None),           # red -> rose magenta (green stem kept)
    'yacht': (22, 1.0, 0.95, None),
    'axe': (0, 1.0, 1.0, '#E9DCC3'),           # white A4 -> warm birch / sand
    'elephant': (0, 1.0, 1.0, '#FFFFFF'),      # blue grey -> lavender grey (GREY_TO), pink cheeks kept
    'karambit': (-13, 1.0, 1.15, None),        # golden yellow -> amber orange (skin kept)
    'modular_shuriken': (0, 1, 1, None),       # see HUE_RULES: orange -> coral red, blue -> violet blue
    'jet': (-42, 0.95, 1.0, None),             # lilac violet -> periwinkle blue
    'sunflower': (0, 1, 1, None),              # see HUE_RULES: yellow -> golden amber, green -> emerald teal
    'tank': (-24, 0.93, 0.9, None),            # grass green -> olive / yellow green
    'darts': (-18, 0.97, 1.0, None),           # cornflower blue -> turquoise (white sheet kept)
    'lamp': (-20, 0.95, 1.0, None),            # orange -> coral red
    'medal': (0, 1, 1, None),                  # see HUE_RULES: red ribbon -> raspberry, gold -> amber gold
    'pumkin': (-8, 1.0, 1.15, None),           # orange -> red orange
    'radish': (0, 1, 1, None),                 # see HUE_RULES: green leaves -> yellow-green, crimson -> plum
    'rocket': (0, 1, 1, None),                 # see HUE_RULES: blue body -> indigo (fins, tip kept)
    'strawberry': (14, 0.95, 1.05, None),      # pink -> coral red
    'tie': (-30, 0.95, 1.0, None),             # blue -> teal
    'tomato': (-10, 0.95, 1.1, None),          # red -> crimson
    'mouse': (-80, 1.0, 0.85, None),           # violet -> slate teal
    'mushroom': (112, 0.85, 1.5, None),        # violet cap -> red cap (white stem kept)
    'santa_claus': (-12, 0.95, 1.0, None),     # red -> crimson
    'sword': (0, 1.0, 1.0, '#FFFFFF'),         # grey -> steel blue grey (GREY_TO)
    'warplane': (0, 1.0, 1.0, '#FFFFFF'),      # grey -> olive drab grey (GREY_TO)
    'fog': (105, 0.9, 0.95, None),             # coral red -> frog green
    'hatchet': (-30, 0.95, 1.0, None),         # cornflower blue -> teal (white blade kept)
    'sea_lion': (38, 0.9, 1.0, None),          # aqua -> ocean blue
    'flying_shuriken': (0, 1, 1, None),        # see HUE_RULES: sky blue strips -> lavender (hands kept)
    'brontosaurus': (55, 0.92, 1.0, None),     # green -> teal
    'hidden_blade': (0, 1, 1, None),           # see HUE_RULES: blue -> teal (skin kept)
    't_rex': (-92, 0.9, 1.5, None),            # green -> orange
    'toy_double_barrel_gun': (0, 1, 1, None),  # see HUE_RULES: pink -> violet, yellow -> amber
    'ninja_star': (0, 1, 1, None),             # see HUE_RULES: orange -> crimson, yellow -> lime
    'kunai': (-14, 1.0, 1.0, None),            # lemon yellow -> golden orange (blue photo -> indigo)
    'ninja_men': (0, 1.0, 1.0, '#FFFFFF'),     # grey -> slate blue (GREY_TO), black kept
    'cute_cat': (-14, 0.95, 1.05, None),       # orange -> red orange
    'dinosaur': (55, 0.92, 1.0, None),         # green -> teal
    'dragon': (75, 0.92, 1.0, None),           # green -> sky blue
    'puppet_lips': (0, 1, 1, None),            # see HUE_RULES: red lips -> magenta (skin kept)
    'camel': (-12, 0.92, 1.15, None),          # sand -> terracotta
    'finger_trap': (150, 0.9, 0.9, None),      # orange -> teal (white kept)
    'heavy_tank': (-30, 0.92, 0.9, None),      # green -> olive
    'fighter_jet': (0, 1, 1, None),            # see HUE_RULES: sky blue -> lavender (green kept)
}
# models whose dark paper must be one single hue in every step: (hue deg, saturation)
DARK_HUE_MAX = {'taxi': 43}
SKIN_KEEP = {'pencil'}                     # faces: skin keeps its colour, only the hair changes
SKIP_HUE = {'claws': [(8, 50)], 'eggplant': [(70, 170)], 'popper': [(0, 50)],
            'taxi': [(180, 215)], 'tree': [(10, 40)], 'truck': [(180, 215)], 'tulip': [(70, 170)], 'karambit': [(5, 31)],
            'jet': [(0, 10), (350, 360)], 'tank': [(0, 12), (348, 360)]}   # hue ranges kept (skin, green cap)
GREY_TO = {'rabbit': (32, 0.26), 'popper': (205, 0.32), 'elephant': (258, 0.2), 'sword': (212, 0.16), 'warplane': (85, 0.12), 'ninja_men': (215, 0.2)}
LIGHT_SOFT = {'sunflower', 'medal', 'karambit', 'pumkin', 'santa_claus', 'finger_trap'}
GREY_LO = {'elephant': 0.1}             # darker shades of the grey paper change too   # grey paper -> tinted grey (hue, saturation)
# per hue range: ((lo, hi) degrees, hue shift, lightness factor, saturation factor) - models with two papers
HUE_RULES = {
    'modular_shuriken': [((0, 45), -18, 0.95, 1.0), ((170, 230), 45, 0.95, 1.0)],
    'sunflower': [((15, 65), -6, 1.04, 1.1), ((65, 170), 24, 0.95, 1.0)],
    'medal': [((330, 360), -28, 0.95, 1.0), ((0, 20), -28, 0.95, 1.0), ((30, 65), 3, 1.04, 1.08)],
    'radish': [((70, 170), -30, 1.0, 1.0), ((320, 360), -25, 0.95, 1.0), ((0, 15), -25, 0.95, 1.0)],
    'rocket': [((180, 250), 30, 0.95, 1.0)],
    'flying_shuriken': [((170, 230), 60, 0.95, 1.1)],
    'hidden_blade': [((190, 250), -35, 0.95, 1.0)],
    'toy_double_barrel_gun': [((330, 360), -40, 0.95, 1.0), ((0, 15), -40, 0.95, 1.0), ((40, 70), 30, 0.95, 1.0)],
    'ninja_star': [((0, 24), -18, 0.95, 1.0), ((38, 60), 35, 0.95, 1.0)],
    'puppet_lips': [((340, 360), -28, 0.95, 1.0), ((0, 6), -28, 0.95, 1.0)],
    'fighter_jet': [((190, 240), 45, 0.95, 1.0)],
}
MIN_CHROMA = {'puppet_lips': 0.45, 'finger_trap': 0.3, 'modular_shuriken': 0.6, 'flying_shuriken': 0.25, 'hidden_blade': 0.3}   # pale skin is less vivid than the paper   # only paper this vivid changes (hands keep their skin)
DARK_TO = {'ninja_face': (222, 0.38, 0.30)}     # (hue, saturation, lightness of the flat sheet)
KEEP = {'#D9342B', '#8E8B86', '#A9A6A0', '#1E2433', '#FBF7EF', '#FFFDF8', '#0F8B8D', '#000000', '#FFFFFF', '#4A3B28', '#3A2A18', '#2A1E10'}


def recolour(svg, key):
    import colorsys, re
    dh, fl, fs, tint = RECOLOUR.get(key, (0, 1, 1, None))
    if (dh, fl, fs, tint) == (0, 1, 1, None) and key not in HUE_RULES:
        return svg

    def f(m):
        h = m.group(0).upper()
        if h in KEEP:
            return h
        r, g, b = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
        if key in SKIN_KEEP and ll > 0.45 and max(r, g, b) - min(r, g, b) < 0.4 and (hh * 360 < 45 or max(r, g, b) - min(r, g, b) < 0.06):
            # skin tones stay light peach (lighter than the house cap that flattened them)
            return '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in
                                           colorsys.hls_to_rgb(27 / 360, min(0.89, ll * 1.01), 0.9))
        if key in DARK_TO and ll < 0.55:        # dark paper, its shades and edges: same hue everywhere
            th, ts, tl = DARK_TO[key]
            # flat sheet: one lightness for the paper, only edges / outlines (very dark) stay darker
            nl = tl if ll > 0.17 else ll
            rgb = colorsys.hls_to_rgb(th / 360, nl, ts)
            return '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in rgb)
        warm_skin = any(a <= hh * 360 <= b for a, b in SKIP_HUE.get(key, ())) and max(r, g, b) - min(r, g, b) > 0.06
        if key in GREY_TO and not warm_skin and GREY_LO.get(key, 0.22) < ll < 0.95 and max(r, g, b) - min(r, g, b) < 0.2:   # all grey-ish paper, back side too
            th, ts = GREY_TO[key]
            rgb = colorsys.hls_to_rgb(th / 360, ll * 0.97, ts)
            return '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in rgb)
        if ss * min(ll, 1 - ll) * 2 < 0.08:    # whites, greys, ink: leave, or tint light paper
            if tint and ll > 0.7:
                tr, tg, tb = [int(tint[i:i + 2], 16) / 255 for i in (1, 3, 5)]
                k = ll / colorsys.rgb_to_hls(tr, tg, tb)[1]
                return '#%02X%02X%02X' % tuple(int(max(0, min(1, v * k)) * 255) for v in (tr, tg, tb))
            return h
        if any(a <= hh * 360 <= b for a, b in SKIP_HUE.get(key, ())):
            return h
        if max(r, g, b) - min(r, g, b) < MIN_CHROMA.get(key, 0):
            return h
        if key in HUE_RULES:
            for (lo, hi), dh2, fl2, fs2 in HUE_RULES[key]:
                if lo <= hh * 360 <= hi:
                    if key in LIGHT_SOFT and ll > 0.78:     # pale sheets: a smaller hue step, else cream turns tan
                        dh2, fl2, fs2 = 0, 1.07, 1.25
                    rgb = colorsys.hls_to_rgb((hh + dh2 / 360) % 1, max(0, min(1, ll * fl2)), max(0, min(1, ss * fs2)))
                    return '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in rgb)
            return h
        nh = (hh + dh / 360) % 1
        fl_, fs_ = fl, fs
        if key in LIGHT_SOFT and ll > 0.78:
            nh, fl_, fs_ = hh, 1.07, 1.25
        if key in DARK_HUE_MAX and ll < 0.55:   # darker yellows turn olive: keep them golden
            nh = min(nh, DARK_HUE_MAX[key] / 360)
        rgb = colorsys.hls_to_rgb(nh, max(0, min(1, ll * fl_)), max(0, min(1, ss * fs_)))
        return '#%02X%02X%02X' % tuple(int(round(v * 255)) for v in rgb)
    return re.sub(r'#[0-9A-Fa-f]{6}\b', f, svg)


def build(key):
    n = len(DESC[key])
    if key in ALL_PHOTO:
        return [K.Raw(recolour(threed.body3(f'{key}_{i}', 12, upright=True), key)) for i in range(1, n + 1)]
    pal = xmas.canon(key, n - 1)
    F = [xmas.body(f'{key}_{i}', MODELS[key][1], palette=pal) for i in range(1, n)]
    if _is_photo(f'{key}_{n}') and key not in FINAL_DRAWING:
        F.append(threed.body3(f'{key}_{n}', 12, upright=True))      # finished photo -> illustration
    else:                                                          # last step is itself a drawing
        F.append(xmas.body(f'{key}_{n}', MODELS[key][1], palette=pal, final=True))
    if key in COLLAGE:
        st = COLLAGE[key]
        st = range(1, n) if st is None else range(1, n + 1) if st == 'all' else st
        for i in st:
            F[i - 1] = collage.body(f'{key}_{i}')
    return [K.Raw(recolour(b, key)) for b in F]


def register(models):
    for key in MODELS:
        xmas.SRC_OF[key] = SRC
        xmas.SYMBOL_RED[key] = True
        threed.SRC_OF[key] = SRC
        if key in xmas.CLEAN:
            threed.MAIN_BASE.add(key)
        if key in xmas.GRAINY:
            threed.SOFT_LINES.add(key)
        if key in SRC_NAME:
            xmas.SRC_NAME[key] = threed.SRC_NAME[key] = SRC_NAME[key]
        models[key] = dict(figs=(lambda key=key: build(key)), accent=recolour(MODELS[key][0], key), desc=DESC[key])
