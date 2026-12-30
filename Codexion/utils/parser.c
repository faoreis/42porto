/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   parser.c                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:29:30 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:29:32 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

int	ft_validate_args(char **argv)
{
	int	i;
	int	is_valid;

	i = 1;
	is_valid = 1;
	while (argv[i] != NULL)
	{
		if (is_valid == 0)
			return (is_valid);
		if (argv[i + 1] == NULL)
			is_valid = ft_is_valid_scheduler(argv[i]);
		else
			is_valid = ft_is_valid_number(argv[i]);
		i++;
	}
	return (is_valid);
}

int	ft_is_valid_scheduler(char *str)
{
	if (str == NULL || str[0] == '\0')
		return (0);
	if (ft_strcmp(str, "fifo") == 0 || ft_strcmp(str, "edf") == 0)
		return (1);
	return (0);
}

int	ft_init_params(char **argv, t_params *p)
{
	if (!ft_to_long(argv[1], 1, &p->number_of_coders)
		|| !ft_to_long(argv[2], 1, &p->time_to_burnout)
		|| !ft_to_long(argv[3], 1, &p->time_to_compile)
		|| !ft_to_long(argv[4], 1, &p->time_to_debug)
		|| !ft_to_long(argv[5], 1, &p->time_to_refactor)
		|| !ft_to_long(argv[6], 1, &p->number_of_compiles_required)
		|| !ft_to_long(argv[7], 0, &p->dongle_cooldown))
		return (0);
	if (ft_strcmp(argv[8], "edf") == 0)
		p->scheduler = EDF;
	else
		p->scheduler = FIFO;
	return (1);
}
